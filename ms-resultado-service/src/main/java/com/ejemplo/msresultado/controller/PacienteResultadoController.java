package com.ejemplo.msresultado.controller;

import com.ejemplo.msresultado.comun.UsuarioActual;
import com.ejemplo.msresultado.dto.ResultadoDtos.InformeDto;
import com.ejemplo.msresultado.dto.ResultadoDtos.SerieDto;
import com.ejemplo.msresultado.service.ResultadoService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Resultados del paciente: solo los suyos y ya publicados (RF-01.2). */
@RestController
@RequestMapping("/api/paciente")
@RequiredArgsConstructor
public class PacienteResultadoController {

    private final ResultadoService resultadoService;
    private final UsuarioActual actual;

    @GetMapping("/evolucion")
    public List<SerieDto> evolucion() {
        return resultadoService.evolucion(actual.get().id());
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
