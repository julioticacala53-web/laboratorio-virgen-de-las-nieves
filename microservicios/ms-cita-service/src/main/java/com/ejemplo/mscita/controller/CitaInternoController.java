package com.ejemplo.mscita.controller;

import com.ejemplo.mscita.dto.CitaDtos.CitaDto;
import com.ejemplo.mscita.dto.CitaDtos.NuevoEvento;
import com.ejemplo.mscita.service.CitaService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/** Rutas que usan los otros microservicios por OpenFeign (no pasan por el Gateway). */
@RestController
@RequestMapping("/interno/citas")
@RequiredArgsConstructor
public class CitaInternoController {

    private final CitaService citaService;

    @GetMapping("/{id}")
    public CitaDto buscar(@PathVariable Long id) {
        return citaService.detalle(id);
    }

    @PostMapping("/lote")
    public List<CitaDto> buscarVarias(@RequestBody List<Long> ids) {
        return citaService.buscarVarias(ids);
    }

    @GetMapping("/paciente/{pacienteId}")
    public List<CitaDto> delPaciente(@PathVariable Long pacienteId) {
        return citaService.delPaciente(pacienteId);
    }

    @PostMapping("/conteo-pacientes")
    public Map<Long, Long> conteo(@RequestBody List<Long> pacienteIds) {
        return citaService.conteoPorPaciente(pacienteIds);
    }

    @GetMapping("/medico/{medicoId}")
    public List<CitaDto> casosDelMedico(@PathVariable Long medicoId, @RequestParam(defaultValue = "") String q) {
        return citaService.casosDelMedico(medicoId, q);
    }

    @PostMapping("/{id}/eventos")
    public CitaDto registrarEvento(@PathVariable Long id, @Valid @RequestBody NuevoEvento evento) {
        return citaService.registrarEvento(id, evento);
    }
}
