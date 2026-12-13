package com.ejemplo.msusuario.service;

import com.ejemplo.msusuario.entity.Usuario;

import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpHeaders;
import org.springframework.http.ResponseCookie;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.util.List;

/**
 * La sesión es un JWT firmado (HS256) guardado en una cookie HttpOnly + SameSite=Strict + Secure:
 * JavaScript no puede leerla (protege contra XSS) y no viaja en peticiones de otros sitios (CSRF).
 */
@Service
public class SesionService {

    public static final String COOKIE = "vn_sesion";
    public static final String EMISOR = "laboratorio-vn";

    private final JwtEncoder encoder;
    private final long horas;
    private final boolean segura;

    public SesionService(JwtEncoder encoder, @Value("${app.jwt.horas}") long horas, @Value("${app.url}") String url) {
        this.encoder = encoder;
        this.horas = horas;
        this.segura = url.startsWith("https://");
    }

    public void abrir(Usuario u, HttpServletResponse res) {
        Instant ahora = Instant.now();
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .issuer(EMISOR)
                .subject(String.valueOf(u.getId()))
                .issuedAt(ahora)
                .expiresAt(ahora.plus(Duration.ofHours(horas)))
                .claim("roles", List.of(u.getRol().name()))
                .claim("v", u.getVersionSesion())
                .claim("nombre", u.getNombreFirma())
                .claim("email", u.getEmail())
                .build();
        String token = encoder.encode(JwtEncoderParameters.from(JwsHeader.with(MacAlgorithm.HS256).build(), claims)).getTokenValue();
        res.addHeader(HttpHeaders.SET_COOKIE, cookie(token, Duration.ofHours(horas)).toString());
    }

    public void cerrar(HttpServletResponse res) {
        res.addHeader(HttpHeaders.SET_COOKIE, cookie("", Duration.ZERO).toString());
    }

    private ResponseCookie cookie(String valor, Duration edad) {
        return ResponseCookie.from(COOKIE, valor).httpOnly(true).secure(segura).sameSite("Strict").path("/api").maxAge(edad).build();
    }
}
