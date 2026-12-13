package com.ejemplo.msresultado.controller;

import com.ejemplo.msresultado.comun.UsuarioActual;
import com.ejemplo.msresultado.dto.ResultadoDtos.CasoDto;
import com.ejemplo.msresultado.dto.ResultadoDtos.InformeDto;
import com.ejemplo.msresultado.service.ResultadoService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Portal del médico especialista: solo casos asignados por el laboratorio (RF-06). */
@RestController
@RequestMapping("/api/medico")
@RequiredArgsConstructor
public class MedicoController {

    private final ResultadoService resultadoService;
    private final UsuarioActual actual;

    @GetMapping("/casos")
    public List<CasoDto> casos(@RequestParam(defaultValue = "") String q) {
        return resultadoService.casosDelMedico(actual.get(), q);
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
