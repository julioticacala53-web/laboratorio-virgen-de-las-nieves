package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.comun.Descargas;
import com.ejemplo.mspago.service.ConfiguracionService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.math.BigDecimal;
import java.util.Map;

/** Datos públicos para pagar con Yape (sin datos sensibles). */
@RestController
@RequestMapping("/api/info")
@RequiredArgsConstructor
public class InfoController {

    public static final BigDecimal RECARGO_DOMICILIO = new BigDecimal("15.00");

    private final ConfiguracionService config;

    @GetMapping
    public Map<String, Object> info() {
        var y = config.yape();
        return Map.of("yapeNumero", y.numero() == null ? "" : y.numero(), "yapeTitular", y.titular() == null ? "" : y.titular(),
                "yapeQr", y.tieneQr(), "recargoDomicilio", RECARGO_DOMICILIO);
    }

    @GetMapping("/yape-qr")
    public ResponseEntity<byte[]> qr() {
        return config.qr().map(b -> Descargas.png(b, false)).orElse(ResponseEntity.notFound().build());
    }
}
