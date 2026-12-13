package com.ejemplo.msusuario.controller;

import com.ejemplo.msusuario.dto.UsuarioInterno;
import com.ejemplo.msusuario.repository.UsuarioRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

/** Rutas que usan los otros microservicios por OpenFeign (no pasan por el Gateway). */
@RestController
@RequestMapping("/interno/usuarios")
@RequiredArgsConstructor
public class UsuarioInternoController {

    private final UsuarioRepository usuarios;

    @GetMapping("/{id}")
    @Transactional(readOnly = true)
    public ResponseEntity<UsuarioInterno> buscar(@PathVariable Long id) {
        return usuarios.findById(id).map(UsuarioInterno::of).map(ResponseEntity::ok).orElse(ResponseEntity.notFound().build());
    }
}
