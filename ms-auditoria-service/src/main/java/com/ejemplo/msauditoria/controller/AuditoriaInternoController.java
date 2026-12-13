package com.ejemplo.msauditoria.controller;

import com.ejemplo.msauditoria.dto.Actividad;
import com.ejemplo.msauditoria.dto.RegistroAuditoria;
import com.ejemplo.msauditoria.service.AuditoriaService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Rutas que usan los otros microservicios por OpenFeign (no pasan por el Gateway). */
@RestController
@RequestMapping("/interno/auditoria")
@RequiredArgsConstructor
public class AuditoriaInternoController {

    private final AuditoriaService auditoriaService;

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public void registrar(@Valid @RequestBody RegistroAuditoria r) {
        auditoriaService.registrar(r);
    }

    @GetMapping("/actividad")
    public List<Actividad> actividad(@RequestParam Long usuarioId, @RequestParam String email) {
        return auditoriaService.actividad(usuarioId, email);
    }
}
