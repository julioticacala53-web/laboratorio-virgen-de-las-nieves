package com.ejemplo.msresultado.comun;

import feign.FeignException;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Ayuda para los fallback de Feign que no pueden inventar un valor por defecto (por ejemplo, crear un pago).
 * Si el otro servicio respondió un error del usuario (4xx) se reenvía su mensaje; si no respondió, 503.
 */
public final class Fallos {

    private static final Pattern DETALLE = Pattern.compile("\"detail\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"");

    private Fallos() {}

    public static ResponseStatusException traducir(Throwable causa, String servicio) {
        if (causa instanceof FeignException f && f.status() >= 400 && f.status() < 500) {
            Matcher m = DETALLE.matcher(f.contentUTF8());
            String detalle = m.find() ? m.group(1).replace("\\\"", "\"") : "No se pudo completar la operación";
            return new ResponseStatusException(HttpStatus.valueOf(f.status()), detalle);
        }
        return new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, servicio + " no está disponible en este momento. Inténtalo en unos minutos.");
    }
}
