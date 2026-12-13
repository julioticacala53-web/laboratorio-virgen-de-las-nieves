package com.ejemplo.msusuario.service;


import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

import java.util.Locale;
import java.util.Set;

/**
 * Política de contraseñas (basada en NIST SP 800-63B): longitud mínima, sin claves comunes
 * y sin reutilizar datos personales. BCrypt solo usa los primeros 72 bytes, por eso el máximo.
 */
public final class PoliticaClave {
    private PoliticaClave() {}

    private static final Set<String> COMUNES = Set.of(
            "12345678", "123456789", "1234567890", "password", "password1", "contraseña", "contrasena", "qwerty123",
            "abc12345", "abcd1234", "11111111", "00000000", "87654321", "iloveyou", "admin123", "administrador",
            "laboratorio", "virgen123", "peru2026", "peru1234", "clave123", "usuario1", "welcome1", "12341234",
            "asdf1234", "qwertyui", "123qweasd", "passw0rd", "p@ssw0rd", "a1b2c3d4", "lima2026", "juliaca1");

    public static void validar(String clave, String... datosPersonales) {
        if (clave == null || clave.length() < 8)
            throw error("La contraseña debe tener al menos 8 caracteres");
        if (clave.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 72)
            throw error("La contraseña es demasiado larga (máximo 72 caracteres)");
        if (!clave.matches(".*\\p{L}.*") || !clave.matches(".*\\d.*"))
            throw error("La contraseña debe combinar letras y números");
        String c = clave.toLowerCase(Locale.ROOT);
        if (COMUNES.contains(c) || c.chars().distinct().count() < 4)
            throw error("Esa contraseña es muy fácil de adivinar, elige otra");
        for (String d : datosPersonales) {
            if (d == null || d.isBlank()) continue;
            String x = d.toLowerCase(Locale.ROOT);
            String local = x.contains("@") ? x.substring(0, x.indexOf('@')) : x;
            if (local.length() >= 4 && c.contains(local))
                throw error("La contraseña no debe contener tu DNI ni tu correo");
        }
    }

    private static ResponseStatusException error(String m) {
        return new ResponseStatusException(HttpStatus.BAD_REQUEST, m);
    }
}
