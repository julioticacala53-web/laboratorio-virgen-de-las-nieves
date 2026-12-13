package com.ejemplo.msresultado.controller;

import com.ejemplo.msresultado.dto.ResultadoDtos.Verificacion;
import com.ejemplo.msresultado.service.ResultadoService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

/** Público: comprueba que un PDF fue emitido por el laboratorio (muestra solo iniciales y DNI parcial). */
@RestController
@RequestMapping("/api/verificar")
@RequiredArgsConstructor
public class VerificarController {

    private final ResultadoService resultadoService;

    @GetMapping("/{codigo}")
    public Verificacion verificar(@PathVariable String codigo) {
        return resultadoService.verificarPublico(codigo);
    }
}
