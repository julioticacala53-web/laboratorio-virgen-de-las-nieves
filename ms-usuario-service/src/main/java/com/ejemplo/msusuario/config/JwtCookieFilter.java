package com.ejemplo.msusuario.config;

import com.ejemplo.msusuario.service.SesionService;
import com.ejemplo.msusuario.repository.UsuarioRepository;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.Cookie;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.List;

/**
 * Lee la cookie de sesión, verifica firma y vencimiento del JWT y además comprueba en la base
 * que la cuenta siga activa y que la sesión no haya sido revocada (cambio de clave / cerrar sesiones).
 */
@RequiredArgsConstructor
public class JwtCookieFilter extends OncePerRequestFilter {

    private final JwtDecoder decoder;
    private final UsuarioRepository usuarios;

    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
        String token = null;
        if (req.getCookies() != null) {
            for (Cookie c : req.getCookies()) if (SesionService.COOKIE.equals(c.getName()) && !c.getValue().isBlank()) token = c.getValue();
        }
        if (token != null) {
            try {
                Jwt jwt = decoder.decode(token);
                if (SesionService.EMISOR.equals(jwt.getClaimAsString("iss"))) {
                    Long id = Long.valueOf(jwt.getSubject());
                    Number v = jwt.getClaim("v");
                    usuarios.findById(id)
                            .filter(u -> u.isActivo() && v != null && u.getVersionSesion() == v.intValue())
                            .ifPresent(u -> {
                                var auth = new UsernamePasswordAuthenticationToken(id, null,
                                        List.of(new SimpleGrantedAuthority("ROLE_" + u.getRol().name())));
                                SecurityContextHolder.getContext().setAuthentication(auth);
                            });
                }
            } catch (JwtException | NumberFormatException ignored) {
                // Token vencido, alterado o mal formado: la petición sigue como anónima
            }
        }
        chain.doFilter(req, res);
    }
}
