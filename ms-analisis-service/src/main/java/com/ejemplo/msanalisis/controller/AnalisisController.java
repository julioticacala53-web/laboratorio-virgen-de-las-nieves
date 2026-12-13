package com.ejemplo.msanalisis.controller;

import com.ejemplo.msanalisis.dto.AnalisisDto;
import com.ejemplo.msanalisis.service.AnalisisService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Catálogo público de análisis (RF-02, sin cuenta). Este servicio corre en 2 instancias (LoadBalancer). */
@Slf4j
@RestController
@RequestMapping("/api/analisis")
@RequiredArgsConstructor
public class AnalisisController {

    private final AnalisisService analisisService;

    @Value("${server.port}")
    private String puerto;

    @GetMapping
    public List<AnalisisDto> listar(@RequestParam(required = false) String q,
                                    @RequestParam(required = false) String categoria) {
        return analisisService.listarActivos(q, categoria);
    }

    @GetMapping("/{id}")
    public ResponseEntity<AnalisisDto> buscar(@PathVariable Long id) {
        log.info("Análisis {} atendido por la instancia del puerto {}", id, puerto);
        return analisisService.buscarPorId(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /** Varios análisis a la vez: lo llaman ms-cita-service y ms-resultado-service por OpenFeign. */
    @GetMapping("/lote")
    public List<AnalisisDto> lote(@RequestParam List<Long> ids) {
        log.info("Lote de análisis {} atendido por la instancia del puerto {}", ids, puerto);
        return analisisService.buscarVarios(ids);
    }
}
