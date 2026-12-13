package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.comun.Auditar;
import com.ejemplo.mspago.comun.Imagenes;
import com.ejemplo.mspago.comun.UsuarioActual;
import com.ejemplo.mspago.dto.PagoDtos.Yape;
import com.ejemplo.mspago.dto.PagoDtos.YapeReq;
import com.ejemplo.mspago.service.ConfiguracionService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

/** Datos de cobro con Yape (número, titular y QR que se muestran al paciente). Solo ADMIN. */
@RestController
@RequestMapping("/api/admin/configuracion")
@RequiredArgsConstructor
public class ConfiguracionController {

    private final ConfiguracionService config;
    private final Auditar auditoria;
    private final UsuarioActual actual;

    @GetMapping("/yape")
    public Yape yape() {
        return config.yape();
    }

    @PutMapping("/yape")
    public Yape guardar(@Valid @RequestBody YapeReq r) {
        config.guardarYape(r.numero(), r.titular().trim());
        auditoria.registrar(actual.get(), "YAPE_CONFIGURADO", "Número ***" + r.numero().substring(6) + " · " + r.titular().trim());
        return config.yape();
    }

    @PostMapping(value = "/yape-qr", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void qr(@RequestParam MultipartFile imagen) {
        config.guardarQr(Imagenes.limpiar(imagen));
        auditoria.registrar(actual.get(), "YAPE_QR_ACTUALIZADO", null);
    }
}
