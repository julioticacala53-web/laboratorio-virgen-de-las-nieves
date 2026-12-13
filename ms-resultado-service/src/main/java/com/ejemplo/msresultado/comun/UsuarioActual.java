package com.ejemplo.msresultado.comun;

import org.springframework.http.HttpStatus;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ResponseStatusException;

import java.util.Optional;

/** Usuario dueño de la sesión de la petición actual. */
@Component
public class UsuarioActual {

    public Optional<SesionUsuario> opcional() {
        Authentication a = SecurityContextHolder.getContext().getAuthentication();
        return a != null && a.getPrincipal() instanceof SesionUsuario u ? Optional.of(u) : Optional.empty();
    }

    public SesionUsuario get() {
        return opcional().orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Tu sesión terminó, vuelve a ingresar"));
    }
}
