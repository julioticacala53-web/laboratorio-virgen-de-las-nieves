package com.ejemplo.mscita.controller;

import com.ejemplo.mscita.comun.UsuarioActual;
import com.ejemplo.mscita.dto.CitaDtos.*;
import com.ejemplo.mscita.entity.EstadoCita;
import com.ejemplo.mscita.service.CitaService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

/** Panel del personal técnico/administrativo (también lo usa el administrador): agenda y flujo de la muestra. */
@RestController
@RequestMapping("/api/personal")
@RequiredArgsConstructor
public class PersonalCitaController {

    private final CitaService citaService;
    private final UsuarioActual actual;

    @GetMapping("/resumen")
    public ResumenDto resumen() {
        return citaService.resumen(LocalDate.now());
    }

    @GetMapping("/citas")
    public List<CitaDto> delDia(@RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate fecha) {
        return citaService.delDia(fecha == null ? LocalDate.now() : fecha);
    }

    /** Bandeja de trabajo: muestras en laboratorio y resultados por validar, de cualquier fecha. */
    @GetMapping("/bandeja")
    public List<CitaDto> bandeja() {
        return citaService.porEstados(List.of(EstadoCita.RECIBIDA, EstadoCita.EN_ANALISIS, EstadoCita.EN_VALIDACION));
    }

    @GetMapping("/citas/{id}")
    public CitaDto detalle(@PathVariable Long id) {
        return citaService.detalle(id);
    }

    @PatchMapping("/citas/{id}/estado")
    public CitaDto estado(@PathVariable Long id, @Valid @RequestBody CambioEstado req) {
        return citaService.cambiarEstado(id, req, actual.get());
    }

    @PatchMapping("/citas/{id}/medico")
    public CitaDto medico(@PathVariable Long id, @RequestBody AsignarMedico req) {
        return citaService.asignarMedico(id, req.medicoId(), actual.get());
    }
}
