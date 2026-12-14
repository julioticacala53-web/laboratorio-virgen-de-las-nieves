package com.ejemplo.msresultado.config;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpStatus;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
import org.springframework.security.web.authentication.www.BasicAuthenticationFilter;
import org.springframework.security.web.csrf.*;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.function.Supplier;

/**
 * Piezas de seguridad que comparten todos los microservicios del laboratorio:
 *  - Sesión: JWT HS256 en cookie HttpOnly (la firma ms-usuario-service con la clave JWT_SECRET).
 *  - CSRF: patrón "double submit cookie" (cookie XSRF-TOKEN + cabecera X-XSRF-TOKEN).
 *  - /interno/**: rutas que solo usan los otros microservicios por Feign (clave compartida, sin CSRF).
 */
@Configuration
public class SeguridadComun {

    /** Configuración base; cada servicio agrega sus permisos por ruta en SecurityConfig. */
    public static HttpSecurity base(HttpSecurity http, JwtDecoder decoder, String claveInterna, SesionVigente sesiones) throws Exception {
        return http.sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .csrf(c -> c.csrfTokenRepository(CookieCsrfTokenRepository.withHttpOnlyFalse())
                        .csrfTokenRequestHandler(new SpaCsrfHandler())
                        .ignoringRequestMatchers("/interno/**"))
                .addFilterAfter(new CsrfCookieFilter(), BasicAuthenticationFilter.class)
                .addFilterBefore(new InternoFilter(claveInterna), BasicAuthenticationFilter.class)
                .addFilterBefore(new JwtCookieFilter(decoder, sesiones), BasicAuthenticationFilter.class)
                .httpBasic(b -> b.disable())
                .formLogin(f -> f.disable())
                .logout(l -> l.disable())
                .exceptionHandling(e -> e.authenticationEntryPoint(new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)));
    }

    @Bean
    JwtDecoder jwtDecoder(@Value("${app.jwt.secret}") String secret) {
        if (secret.getBytes(StandardCharsets.UTF_8).length < 32)
            throw new IllegalStateException("JWT_SECRET debe tener al menos 32 caracteres");
        SecretKey key = new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        return NimbusJwtDecoder.withSecretKey(key).macAlgorithm(MacAlgorithm.HS256).build();
    }

    /** Manejo de CSRF recomendado por Spring para aplicaciones de una sola página. */
    static final class SpaCsrfHandler implements CsrfTokenRequestHandler {
        private final CsrfTokenRequestHandler plano = new CsrfTokenRequestAttributeHandler();
        private final CsrfTokenRequestHandler xor = new XorCsrfTokenRequestAttributeHandler();

        @Override
        public void handle(HttpServletRequest req, HttpServletResponse res, Supplier<CsrfToken> token) {
            xor.handle(req, res, token);
            token.get();
        }

        @Override
        public String resolveCsrfTokenValue(HttpServletRequest req, CsrfToken token) {
            String cabecera = req.getHeader(token.getHeaderName());
            return (StringUtils.hasText(cabecera) ? plano : xor).resolveCsrfTokenValue(req, token);
        }
    }

    /** Asegura que la cookie XSRF-TOKEN exista desde la primera petición. */
    static final class CsrfCookieFilter extends OncePerRequestFilter {
        @Override
        protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
            CsrfToken t = (CsrfToken) req.getAttribute(CsrfToken.class.getName());
            if (t != null) t.getToken();
            chain.doFilter(req, res);
        }
    }

    /** Las rutas /interno/** solo responden si la petición trae la clave que comparten los microservicios. */
    static final class InternoFilter extends OncePerRequestFilter {
        private final String clave;

        InternoFilter(String clave) {
            if (clave == null || clave.length() < 16)
                throw new IllegalStateException("Falta CLAVE_INTERNA (mínimo 16 caracteres) para proteger las rutas /interno/**");
            this.clave = clave;
        }

        @Override
        protected boolean shouldNotFilter(HttpServletRequest req) {
            return !req.getRequestURI().startsWith("/interno/");
        }

        @Override
        protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
            if (!clave.equals(req.getHeader(FeignConfig.CABECERA))) {
                res.sendError(HttpServletResponse.SC_FORBIDDEN);
                return;
            }
            chain.doFilter(req, res);
        }
    }
}
