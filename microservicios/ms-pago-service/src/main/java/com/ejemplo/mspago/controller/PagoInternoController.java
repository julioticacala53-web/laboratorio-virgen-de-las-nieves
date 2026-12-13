package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.dto.PagoDto;
import com.ejemplo.mspago.dto.PagoDtos.CobroSede;
import com.ejemplo.mspago.dto.PagoDtos.PagoNuevo;
import com.ejemplo.mspago.service.PagoService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Rutas que usa ms-cita-service por OpenFeign (no pasan por el Gateway). */
@RestController
@RequestMapping("/interno/pagos")
@RequiredArgsConstructor
public class PagoInternoController {

    private final PagoService pagoService;

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public PagoDto crear(@Valid @RequestBody PagoNuevo req) {
        return pagoService.crear(req);
    }

    @PostMapping("/lote")
    public List<PagoDto> deCitas(@RequestBody List<Long> citaIds) {
        return pagoService.deCitas(citaIds);
    }

    @PostMapping("/cita/{citaId}/cobro-sede")
    public PagoDto cobrarEnSede(@PathVariable Long citaId, @RequestBody CobroSede cobro) {
        return pagoService.cobrarEnSede(citaId, cobro);
    }

    @GetMapping("/por-confirmar/conteo")
    public long porConfirmar() {
        return pagoService.contarPorConfirmar();
    }
}
