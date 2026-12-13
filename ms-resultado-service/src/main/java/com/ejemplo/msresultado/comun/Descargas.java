package com.ejemplo.msresultado.comun;

import org.springframework.http.CacheControl;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;

/** Respuestas de archivos con datos sensibles: sin caché en el navegador ni en proxies. */
public final class Descargas {
    private Descargas() {}

    public static ResponseEntity<byte[]> pdf(byte[] b, String nombre) {
        return ResponseEntity.ok()
                .contentType(MediaType.APPLICATION_PDF)
                .cacheControl(CacheControl.noStore())
                .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition.inline().filename(nombre).build().toString())
                .body(b);
    }

    public static ResponseEntity<byte[]> png(byte[] b, boolean privada) {
        return ResponseEntity.ok().contentType(MediaType.IMAGE_PNG)
                .cacheControl(privada ? CacheControl.noStore() : CacheControl.maxAge(java.time.Duration.ofMinutes(10)))
                .body(b);
    }
}
