package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.comun.UsuarioActual;
import com.ejemplo.mspago.service.PagoService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Map;

/** El paciente reporta su pago en línea: Yape, Plin o transferencia (número de operación y captura opcional). */
@RestController
@RequestMapping("/api/paciente/pagos")
@RequiredArgsConstructor
public class PacientePagoController {

    private final PagoService pagoService;
    private final UsuarioActual actual;

    @PostMapping(value = "/{citaId}", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public Map<String, Object> reportar(@PathVariable Long citaId, @RequestParam(defaultValue = "YAPE") String metodo,
                                        @RequestParam String operacion, @RequestParam(required = false) String celular,
                                        @RequestParam(required = false) String banco,
                                        @RequestParam(required = false) MultipartFile captura) {
        return pagoService.reportar(actual.get(), citaId, metodo, operacion, celular, banco, captura);
    }
}
