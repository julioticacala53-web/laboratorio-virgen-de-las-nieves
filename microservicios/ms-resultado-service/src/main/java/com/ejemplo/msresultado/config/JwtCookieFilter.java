package com.ejemplo.msresultado.config;

import com.ejemplo.msresultado.comun.SesionUsuario;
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
 * Lee la cookie de sesión que emite ms-usuario-service y verifica su firma y vencimiento.
 * El JWT ya trae el id, el rol, el nombre y el correo, así este servicio no necesita leer la base de usuarios.
 */
@RequiredArgsConstructor
public class JwtCookieFilter extends OncePerRequestFilter {

    public static final String COOKIE = "vn_sesion";
    static final String EMISOR = "laboratorio-vn";

    private final JwtDecoder decoder;
    private final SesionVigente sesiones;

    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
        String token = null;
        if (req.getCookies() != null) {
            for (Cookie c : req.getCookies()) if (COOKIE.equals(c.getName()) && !c.getValue().isBlank()) token = c.getValue();
        }
        if (token != null) {
            try {
                Jwt jwt = decoder.decode(token);
                List<String> roles = jwt.getClaimAsStringList("roles");
                Object v = jwt.getClaim("v");
                if (EMISOR.equals(jwt.getClaimAsString("iss")) && roles != null && !roles.isEmpty()
                        && sesiones.vigente(Long.valueOf(jwt.getSubject()), v instanceof Number n ? n : null)) {
                    SesionUsuario u = new SesionUsuario(Long.valueOf(jwt.getSubject()), roles.get(0),
                            jwt.getClaimAsString("nombre"), jwt.getClaimAsString("email"));
                    var auth = new UsernamePasswordAuthenticationToken(u, null, List.of(new SimpleGrantedAuthority("ROLE_" + u.rol())));
                    SecurityContextHolder.getContext().setAuthentication(auth);
                }
            } catch (JwtException | NumberFormatException ignored) {
                // Token vencido, alterado o mal formado: la petición sigue como anónima
            }
        }
        chain.doFilter(req, res);
    }
}
