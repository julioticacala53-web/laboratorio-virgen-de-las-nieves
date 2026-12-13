package com.ejemplo.msresultado.controller;

import com.ejemplo.msresultado.comun.UsuarioActual;
import com.ejemplo.msresultado.dto.ResultadoDtos.*;
import com.ejemplo.msresultado.service.ResultadoService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

/** Carga, validación y consulta de resultados por el personal del laboratorio. */
@RestController
@RequestMapping("/api/personal")
@RequiredArgsConstructor
public class PersonalResultadoController {

    private final ResultadoService resultadoService;
    private final UsuarioActual actual;

    @GetMapping("/citas/{id}/plantilla")
    public Plantilla plantilla(@PathVariable Long id) {
        return resultadoService.plantilla(id);
    }

    @PutMapping("/citas/{id}/resultado")
    public InformeDto resultado(@PathVariable Long id, @Valid @RequestBody NuevoResultado req) {
        return resultadoService.registrar(id, req, actual.get());
    }

    @PostMapping("/citas/{id}/validar")
    public InformeDto validar(@PathVariable Long id) {
        return resultadoService.validar(id, actual.get());
    }

    @PostMapping("/citas/{id}/devolver")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void devolver(@PathVariable Long id, @Valid @RequestBody Nota req) {
        resultadoService.devolver(id, req.nota(), actual.get());
    }

    @GetMapping("/resultados/{citaId}")
    public InformeDto informe(@PathVariable Long citaId) {
        return resultadoService.informe(citaId, actual.get());
    }

    @GetMapping("/resultados/{citaId}/pdf")
    public ResponseEntity<byte[]> pdf(@PathVariable Long citaId) {
        return resultadoService.pdf(citaId, actual.get());
    }
}
