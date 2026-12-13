package com.ejemplo.msusuario.comun;

import com.ejemplo.msusuario.entity.Usuario;
import com.ejemplo.msusuario.repository.UsuarioRepository;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ResponseStatusException;

import java.util.Optional;

/** Usuario dueño de la sesión de la petición actual. */
@Component
@RequiredArgsConstructor
public class UsuarioActual {
    private final UsuarioRepository usuarios;

    public Optional<Usuario> opcional() {
        Authentication a = SecurityContextHolder.getContext().getAuthentication();
        if (a == null || !(a.getPrincipal() instanceof Long id)) return Optional.empty();
        return usuarios.findById(id).filter(Usuario::isActivo);
    }

    public Usuario get() {
        return opcional().orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Tu sesión terminó, vuelve a ingresar"));
    }
}
