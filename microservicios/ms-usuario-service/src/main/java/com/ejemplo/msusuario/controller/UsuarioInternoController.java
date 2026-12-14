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

    /** Estado de la sesión: los otros servicios lo consultan para cortar al instante las sesiones anuladas. */
    @GetMapping("/{id}/sesion")
    @Transactional(readOnly = true)
    public java.util.Map<String, Object> sesion(@PathVariable Long id) {
        return usuarios.findById(id)
                .<java.util.Map<String, Object>>map(u -> java.util.Map.of("activo", u.isActivo(), "version", u.getVersionSesion()))
                .orElse(java.util.Map.of("activo", false, "version", -1));
    }
}
