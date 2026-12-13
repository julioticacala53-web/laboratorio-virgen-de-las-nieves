package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.comun.UsuarioActual;
import com.ejemplo.mspago.service.PagoService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Map;

/** El paciente reporta su Yape (número de operación, celular y captura opcional). */
@RestController
@RequestMapping("/api/paciente/pagos")
@RequiredArgsConstructor
public class PacientePagoController {

    private final PagoService pagoService;
    private final UsuarioActual actual;

    @PostMapping(value = "/{citaId}", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public Map<String, Object> reportarYape(@PathVariable Long citaId, @RequestParam String operacion, @RequestParam String celular,
                                            @RequestParam(required = false) MultipartFile captura) {
        return pagoService.reportarYape(actual.get(), citaId, operacion, celular, captura);
    }
}
