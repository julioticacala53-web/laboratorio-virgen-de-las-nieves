package com.ejemplo.msauditoria.controller;

import com.ejemplo.msauditoria.dto.Pagina;
import com.ejemplo.msauditoria.entity.Auditoria;
import com.ejemplo.msauditoria.service.AuditoriaService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

/** Consulta de la bitácora (solo ADMIN). */
@RestController
@RequestMapping("/api/admin/auditoria")
@RequiredArgsConstructor
public class AuditoriaController {

    private final AuditoriaService auditoriaService;

    @GetMapping
    public Pagina<Auditoria> listar(@RequestParam(defaultValue = "") String accion, @RequestParam(defaultValue = "") String q,
                                  @RequestParam(defaultValue = "0") int pagina) {
        return auditoriaService.buscar(accion, q, pagina);
    }

    @GetMapping("/verificar")
    public Map<String, Object> verificar() {
        return auditoriaService.verificar();
    }
}
