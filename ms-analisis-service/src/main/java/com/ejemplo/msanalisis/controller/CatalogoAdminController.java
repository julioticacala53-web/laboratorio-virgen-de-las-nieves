package com.ejemplo.msanalisis.controller;

import com.ejemplo.msanalisis.comun.UsuarioActual;
import com.ejemplo.msanalisis.dto.AnalisisDto;
import com.ejemplo.msanalisis.dto.AnalisisReq;
import com.ejemplo.msanalisis.service.AnalisisService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Mantenimiento del catálogo (solo ADMIN): GET, POST, PUT /{id} y DELETE /{id}. */
@RestController
@RequestMapping("/api/admin/catalogo")
@RequiredArgsConstructor
public class CatalogoAdminController {

    private final AnalisisService analisisService;
    private final UsuarioActual actual;

    @GetMapping
    public List<AnalisisDto> listar() {
        return analisisService.listarTodos();
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public AnalisisDto crear(@Valid @RequestBody AnalisisReq r) {
        return analisisService.crear(r, actual.get());
    }

    @PutMapping("/{id}")
    public AnalisisDto editar(@PathVariable Long id, @Valid @RequestBody AnalisisReq r) {
        return analisisService.actualizar(id, r, actual.get());
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> eliminar(@PathVariable Long id) {
        analisisService.desactivar(id, actual.get());
        return ResponseEntity.noContent().build();
    }
}
