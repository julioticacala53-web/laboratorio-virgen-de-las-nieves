package com.ejemplo.mscita.controller;

import com.ejemplo.mscita.comun.UsuarioActual;
import com.ejemplo.mscita.dto.CitaDtos.CitaDto;
import com.ejemplo.mscita.dto.CitaDtos.NuevaCita;
import com.ejemplo.mscita.service.CitaService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Citas del paciente: todo se filtra por su propia cuenta (RF-01.2). */
@RestController
@RequestMapping("/api/paciente/citas")
@RequiredArgsConstructor
public class PacienteCitaController {

    private final CitaService citaService;
    private final UsuarioActual actual;

    @GetMapping
    public List<CitaDto> misCitas() {
        return citaService.delPaciente(actual.get().id());
    }

    @GetMapping("/{id}")
    public CitaDto detalle(@PathVariable Long id) {
        return citaService.detalleDelPaciente(actual.get(), id);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public CitaDto reservar(@Valid @RequestBody NuevaCita req) {
        return citaService.reservar(actual.get(), req);
    }

    @PatchMapping("/{id}/cancelar")
    public CitaDto cancelar(@PathVariable Long id) {
        return citaService.cancelar(actual.get(), id);
    }
}
