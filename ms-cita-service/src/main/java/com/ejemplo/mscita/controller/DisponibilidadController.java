package com.ejemplo.mscita.controller;

import com.ejemplo.mscita.service.CitaService;
import com.ejemplo.mscita.entity.Modalidad;

import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

/** Horarios ocupados de un día, para mostrar al reservar. */
@RestController
@RequestMapping("/api/disponibilidad")
@RequiredArgsConstructor
public class DisponibilidadController {
    private final CitaService citas;

    @GetMapping
    public List<String> ocupados(@RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate fecha,
                                 @RequestParam(defaultValue = "SEDE") Modalidad modalidad) {
        return citas.ocupados(fecha, modalidad);
    }
}
