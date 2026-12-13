package com.ejemplo.msusuario.controller;

import com.ejemplo.msusuario.dto.AuthDtos.*;
import com.ejemplo.msusuario.comun.Auditar;
import com.ejemplo.msusuario.dto.AuthDtos;
import com.ejemplo.msusuario.service.AuthService;
import com.ejemplo.msusuario.service.SesionService;
import com.ejemplo.msusuario.comun.UsuarioActual;

import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

/** Un solo acceso para todos los roles: correo + contraseña. */
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService auth;
    private final SesionService sesion;
    private final UsuarioActual actual;
    private final Auditar auditoria;

    @PostMapping("/login")
    public Perfil login(@Valid @RequestBody Login req, HttpServletResponse res) {
        return auth.login(req, res);
    }

    @PostMapping("/logout")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void logout(Authentication a, HttpServletResponse res) {
        if (a != null) actual.opcional().ifPresent(u -> auditoria.registrar(u, "LOGOUT", null));
        sesion.cerrar(res);
    }

    /** Perfil de la sesión actual; 204 si no hay sesión (así el navegador no muestra errores al abrir la página). */
    @GetMapping("/me")
    public ResponseEntity<Perfil> me() {
        return actual.opcional().map(u -> ResponseEntity.ok(Perfil.of(u))).orElse(ResponseEntity.noContent().build());
    }

    @PostMapping("/registro")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public Mensaje registro(@Valid @RequestBody Registro req) {
        auth.registrar(req);
        return new Mensaje(AuthService.MSG_REGISTRO);
    }

    @PostMapping("/verificar")
    public Mensaje verificar(@Valid @RequestBody Token req) {
        auth.verificar(req.token());
        return new Mensaje("¡Correo confirmado! Ya puedes ingresar.");
    }

    @PostMapping("/reenviar")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public Mensaje reenviar(@Valid @RequestBody Email_ req) {
        auth.reenviarVerificacion(req.email());
        return new Mensaje("Si tu cuenta está pendiente de confirmar, te enviamos un nuevo enlace.");
    }

    @PostMapping("/olvide")
    @ResponseStatus(HttpStatus.ACCEPTED)
    public Mensaje olvide(@Valid @RequestBody Email_ req) {
        auth.olvide(req.email());
        return new Mensaje(AuthService.MSG_OLVIDE);
    }

    @PostMapping("/crear-clave")
    public ResponseEntity<Perfil> crearClave(@Valid @RequestBody CrearClave req, HttpServletResponse res) {
        Perfil p = auth.crearClave(req, res);
        return p == null ? ResponseEntity.noContent().build() : ResponseEntity.ok(p);
    }
}
