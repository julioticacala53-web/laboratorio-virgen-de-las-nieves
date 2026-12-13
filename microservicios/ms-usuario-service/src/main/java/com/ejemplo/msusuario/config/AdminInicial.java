package com.ejemplo.msusuario.config;

import com.ejemplo.msusuario.comun.Auditar;
import com.ejemplo.msusuario.dto.AuthDtos;
import com.ejemplo.msusuario.comun.CorreoService;
import com.ejemplo.msusuario.service.PoliticaClave;
import com.ejemplo.msusuario.entity.Rol;
import com.ejemplo.msusuario.entity.TokenCuenta;
import com.ejemplo.msusuario.service.TokenService;
import com.ejemplo.msusuario.entity.Usuario;
import com.ejemplo.msusuario.repository.UsuarioRepository;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.core.annotation.Order;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/**
 * Crea la cuenta del administrador la primera vez, con el correo de ADMIN_EMAIL.
 * Si ADMIN_PASSWORD está vacío, se envía una invitación por correo para que él mismo cree su contraseña.
 */
@Slf4j
@Order(1)
@Component
@RequiredArgsConstructor
public class AdminInicial implements ApplicationRunner {

    private final UsuarioRepository usuarios;
    private final PasswordEncoder encoder;
    private final TokenService tokens;
    private final CorreoService correo;
    private final Auditar auditoria;

    @Value("${app.admin.email:}") private String email;
    @Value("${app.admin.password:}") private String password;
    @Value("${app.admin.nombres:Administrador}") private String nombres;
    @Value("${app.admin.apellidos:del Laboratorio}") private String apellidos;
    @Value("${app.admin.dni:}") private String dni;

    @Override
    @Transactional
    public void run(ApplicationArguments args) {
        if (usuarios.existsByRol(Rol.ADMIN)) return;
        if (email == null || email.isBlank()) {
            log.warn("No hay administrador. Define ADMIN_EMAIL en el archivo .env y reinicia.");
            return;
        }
        Usuario u = new Usuario();
        u.setEmail(AuthDtos.normalizarEmail(email));
        u.setNombres(nombres.trim());
        u.setApellidos(apellidos.trim());
        u.setDni(dni == null || dni.isBlank() ? null : dni.trim());
        u.setRol(Rol.ADMIN);
        u.setCargo("Director del laboratorio");
        u.setEmailVerificado(true);
        if (password != null && !password.isBlank()) {
            try {
                PoliticaClave.validar(password, u.getEmail());
                u.setPassword(encoder.encode(password));
            } catch (Exception e) {
                log.warn("ADMIN_PASSWORD no cumple la política de contraseñas; se enviará una invitación por correo");
            }
        }
        usuarios.save(u);
        auditoria.registrar(u, "ADMIN_INICIAL", "Cuenta de administrador creada al iniciar el sistema");
        if (u.getPassword() == null) {
            String t = tokens.emitir(u, TokenCuenta.Tipo.INVITACION);
            correo.enviar(u.getEmail(), "Activa tu cuenta de administrador", "Activa tu cuenta de administrador", "Hola:",
                    new String[]{"Se creó la cuenta de administrador del portal del Laboratorio Clínico Virgen de las Nieves.",
                            "Crea tu contraseña para empezar a registrar médicos y personal."},
                    "Crear mi contraseña", correo.url("/activar?token=" + t), "El enlace vence en 72 horas.");
            log.info("Administrador creado: se envió la invitación a {}", u.getEmail());
        } else {
            log.info("Administrador creado: {}", u.getEmail());
        }
    }
}
