package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.comun.Descargas;
import com.ejemplo.mspago.comun.UsuarioActual;
import com.ejemplo.mspago.dto.PagoDtos.Revision;
import com.ejemplo.mspago.service.PagoService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/** El personal revisa los Yape reportados por los pacientes. */
@RestController
@RequestMapping("/api/personal/pagos")
@RequiredArgsConstructor
public class PersonalPagoController {

    private final PagoService pagoService;
    private final UsuarioActual actual;

    @GetMapping
    public List<Map<String, Object>> porConfirmar() {
        return pagoService.porConfirmar();
    }

    @GetMapping("/{citaId}/comprobante")
    public ResponseEntity<byte[]> comprobante(@PathVariable Long citaId) {
        return pagoService.comprobante(citaId).map(b -> Descargas.png(b, true)).orElse(ResponseEntity.notFound().build());
    }

    @PostMapping("/{citaId}/revision")
    public Map<String, Object> revisar(@PathVariable Long citaId, @Valid @RequestBody Revision req) {
        return pagoService.revisar(citaId, req.aprobar(), req.motivo(), actual.get());
    }
}
