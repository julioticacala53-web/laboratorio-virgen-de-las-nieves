package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.comun.Descargas;
import com.ejemplo.mspago.service.ConfiguracionService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.math.BigDecimal;
import java.util.LinkedHashMap;
import java.util.Map;

/** Datos públicos para pagar (Yape, Plin y transferencia); son los mismos que el paciente ve al pagar. */
@RestController
@RequestMapping("/api/info")
@RequiredArgsConstructor
public class InfoController {

    public static final BigDecimal RECARGO_DOMICILIO = new BigDecimal("15.00");

    private final ConfiguracionService config;

    @GetMapping
    public Map<String, Object> info() {
        Map<String, Object> m = new LinkedHashMap<>();
        for (String t : new String[]{"yape", "plin"}) {
            var b = config.billetera(t);
            m.put(t + "Numero", b.numero() == null ? "" : b.numero());
            m.put(t + "Titular", b.titular() == null ? "" : b.titular());
            m.put(t + "Qr", b.tieneQr());
        }
        var tr = config.transferencia();
        m.put("transferencia", tr == null ? Map.of() : tr);
        m.put("recargoDomicilio", RECARGO_DOMICILIO);
        return m;
    }

    /** QR de Yape o Plin: /api/info/yape-qr o /api/info/plin-qr. */
    @GetMapping("/{tipo:yape|plin}-qr")
    public ResponseEntity<byte[]> qr(@PathVariable String tipo) {
        return config.qr(tipo).map(b -> Descargas.png(b, false)).orElse(ResponseEntity.notFound().build());
    }
}
