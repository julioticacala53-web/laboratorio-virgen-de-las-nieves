package com.ejemplo.msusuario.controller;

import com.ejemplo.msusuario.comun.Auditar;
import com.ejemplo.msusuario.dto.AuthDtos;
import com.ejemplo.msusuario.service.AuthService;
import com.ejemplo.msusuario.comun.CorreoService;
import com.ejemplo.msusuario.entity.Rol;
import com.ejemplo.msusuario.entity.TokenCuenta;
import com.ejemplo.msusuario.service.TokenService;
import com.ejemplo.msusuario.entity.Usuario;
import com.ejemplo.msusuario.comun.UsuarioActual;
import com.ejemplo.msusuario.repository.UsuarioRepository;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDateTime;
import java.util.Arrays;
import java.util.List;

/**
 * Gestión de cuentas del equipo. El administrador nunca define ni ve contraseñas:
 * la persona recibe una invitación por correo y crea la suya (RF-07).
 */
@RestController
@RequestMapping("/api/admin/usuarios")
@RequiredArgsConstructor
public class UsuariosAdminController {

    private final UsuarioRepository usuarios;
    private final TokenService tokens;
    private final CorreoService correo;
    private final Auditar auditoria;
    private final UsuarioActual actual;
    private final AuthService auth;

    public record NuevoUsuario(
            @NotNull Rol rol,
            @NotBlank @Pattern(regexp = AuthDtos.NOMBRE, message = "Nombres no válidos") String nombres,
            @NotBlank @Pattern(regexp = AuthDtos.NOMBRE, message = "Apellidos no válidos") String apellidos,
            @NotBlank @Pattern(regexp = "^[0-9]{8}$", message = "El DNI debe tener 8 dígitos") String dni,
            @NotBlank @Email(message = "Correo no válido") @Size(max = 120) String email,
            @Pattern(regexp = "^(9[0-9]{8})?$", message = "El celular debe tener 9 dígitos y empezar con 9") String celular,
            @NotBlank @Pattern(regexp = "^[FM]$", message = "Indica el sexo") String sexo,
            @Pattern(regexp = "^([0-9]{4,6})?$", message = "El CMP tiene de 4 a 6 dígitos") String cmp,
            @Pattern(regexp = "^([0-9]{3,6})?$", message = "El RNE tiene de 3 a 6 dígitos") String rne,
            @Size(max = 80) String especialidad,
            @Size(max = 80) String cargo,
            @Pattern(regexp = "^([A-Za-z]{2,5} ?[0-9]{3,7})?$", message = "Colegiatura: siglas y número, ej. CTMP 12345") String colegiatura) {}

    public record UsuarioDto(Long id, String nombre, String nombres, String apellidos, String email, String rol, String dni,
                             String celular, String sexo, String cmp, String rne, String especialidad, String cargo, String colegiatura,
                             boolean activo, String cuenta, LocalDateTime ultimoAcceso, LocalDateTime creadoEn) {
        static UsuarioDto of(Usuario u) {
            String cuenta = u.getPassword() == null ? "INVITADA" : !u.isEmailVerificado() ? "POR_VERIFICAR" : u.bloqueado() ? "BLOQUEADA" : "ACTIVA";
            return new UsuarioDto(u.getId(), u.getNombreFirma(), u.getNombres(), u.getApellidos(), u.getEmail(), u.getRol().name(),
                    u.getDni(), u.getCelular(), u.getSexo(), u.getCmp(), u.getRne(), u.getEspecialidad(), u.getCargo(), u.getColegiatura(),
                    u.isActivo(), cuenta, u.getUltimoAcceso(), u.getCreadoEn());
        }
    }

    @GetMapping
    @Transactional(readOnly = true)
    public List<UsuarioDto> listar(@RequestParam(defaultValue = "") String rol, @RequestParam(defaultValue = "") String q) {
        List<Rol> roles = rol.isBlank() ? List.of(Rol.MEDICO, Rol.PERSONAL, Rol.ADMIN)
                : Arrays.stream(Rol.values()).filter(r -> r.name().equals(rol)).toList();
        return usuarios.buscar(roles, q.trim().toLowerCase()).stream().map(UsuarioDto::of).toList();
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    @Transactional
    public UsuarioDto crear(@Valid @RequestBody NuevoUsuario r) {
        if (r.rol() == Rol.PACIENTE) throw error(HttpStatus.BAD_REQUEST, "Los pacientes crean su propia cuenta desde el portal");
        String email = AuthDtos.normalizarEmail(r.email());
        String cmp = vacio(r.cmp()), rne = vacio(r.rne()), esp = vacio(r.especialidad()), cargo = vacio(r.cargo());
        if (r.rol() == Rol.MEDICO) {
            if (cmp == null) throw error(HttpStatus.BAD_REQUEST, "El número de CMP (Colegio Médico del Perú) es obligatorio");
            if (esp == null) throw error(HttpStatus.BAD_REQUEST, "Indica la especialidad del médico");
            if (usuarios.existsByCmp(cmp)) throw error(HttpStatus.CONFLICT, "Ya existe un médico con el CMP " + cmp);
        } else {
            if (cargo == null) throw error(HttpStatus.BAD_REQUEST, "Indica el cargo");
            cmp = null; rne = null; esp = null;
        }
        if (usuarios.existsByEmail(email)) throw error(HttpStatus.CONFLICT, "Ya existe una cuenta con ese correo");
        if (usuarios.existsByDni(r.dni())) throw error(HttpStatus.CONFLICT, "Ya existe una cuenta con ese DNI");

        Usuario u = new Usuario();
        u.setRol(r.rol());
        u.setNombres(AuthDtos.capitalizar(r.nombres()));
        u.setApellidos(AuthDtos.capitalizar(r.apellidos()));
        u.setDni(r.dni());
        u.setEmail(email);
        u.setCelular(vacio(r.celular()));
        u.setSexo(r.sexo());
        u.setCmp(cmp);
        u.setRne(rne);
        u.setEspecialidad(esp);
        u.setCargo(r.rol() == Rol.MEDICO ? null : cargo);
        u.setColegiatura(vacio(r.colegiatura()) == null ? null : r.colegiatura().trim().toUpperCase());
        usuarios.save(u);
        auditoria.registrar(actual.get(), "USUARIO_CREADO", r.rol() + " · " + u.getNombreFirma() + " · " + email + (cmp == null ? "" : " · CMP " + cmp));
        invitar(u);
        return UsuarioDto.of(u);
    }

    @PostMapping("/{id}/invitacion")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Transactional
    public void reenviar(@PathVariable Long id) {
        Usuario u = buscar(id);
        if (u.getPassword() != null) throw error(HttpStatus.CONFLICT, "Esta persona ya activó su cuenta");
        if (tokens.recientes(u, TokenCuenta.Tipo.INVITACION) >= 5) throw error(HttpStatus.TOO_MANY_REQUESTS, "Ya se enviaron varias invitaciones en la última hora");
        auditoria.registrar(actual.get(), "INVITACION_REENVIADA", u.getEmail());
        invitar(u);
    }

    public record CambioActivo(boolean activo) {}

    @PatchMapping("/{id}/activo")
    @Transactional
    public UsuarioDto activo(@PathVariable Long id, @RequestBody CambioActivo req) {
        Usuario yo = actual.get();
        Usuario u = buscar(id);
        if (u.getId().equals(yo.getId())) throw error(HttpStatus.CONFLICT, "No puedes desactivar tu propia cuenta");
        if (u.isActivo() == req.activo()) return UsuarioDto.of(u);
        u.setActivo(req.activo());
        u.setVersionSesion(u.getVersionSesion() + 1);   // corta de inmediato sus sesiones abiertas
        if (req.activo()) { u.setIntentosFallidos(0); u.setBloqueadoHasta(null); }
        auditoria.registrar(yo, req.activo() ? "USUARIO_ACTIVADO" : "USUARIO_DESACTIVADO", u.getRol() + " · " + u.getEmail());
        return UsuarioDto.of(u);
    }

    // ---- Pacientes que no reciben el correo de confirmación ----

    public record CambioCorreo(@NotBlank(message = "Escribe el correo") @Email(message = "Correo no válido") @Size(max = 120) String email) {}

    /** Reenvía el correo de confirmación a un paciente que aún no confirmó. */
    @PostMapping("/{id}/verificacion")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    @Transactional
    public void reenviarVerificacion(@PathVariable Long id) {
        Usuario u = porVerificar(id);
        if (tokens.recientes(u, TokenCuenta.Tipo.VERIFICAR) >= 6) throw error(HttpStatus.TOO_MANY_REQUESTS, "Ya se enviaron varios correos en la última hora. Revisa que el correo esté bien escrito.");
        auditoria.registrar(actual.get(), "VERIFICACION_REENVIADA", u.getEmail());
        auth.enviarVerificacion(u);
    }

    /** Corrige el correo mal escrito de un paciente que aún no confirmó y le envía la confirmación al correo nuevo. */
    @PatchMapping("/{id}/correo")
    @Transactional
    public UsuarioDto corregirCorreo(@PathVariable Long id, @Valid @RequestBody CambioCorreo req) {
        Usuario u = porVerificar(id);
        String nuevo = AuthDtos.normalizarEmail(req.email());
        if (nuevo.equals(u.getEmail())) throw error(HttpStatus.CONFLICT, "Es el mismo correo que ya tiene");
        if (usuarios.existsByEmail(nuevo)) throw error(HttpStatus.CONFLICT, "Ese correo ya pertenece a otra cuenta");
        String anterior = u.getEmail();
        u.setEmail(nuevo);
        u.setVersionSesion(u.getVersionSesion() + 1);
        auditoria.registrar(actual.get(), "CORREO_CORREGIDO", "Paciente #" + u.getId() + ": " + anterior + " → " + nuevo);
        auth.enviarVerificacion(u);
        return UsuarioDto.of(u);
    }

    /** Confirma la cuenta a mano cuando el paciente demostró en la sede (con su DNI) que el correo es suyo. */
    @PostMapping("/{id}/verificacion-manual")
    @Transactional
    public UsuarioDto confirmarManual(@PathVariable Long id) {
        Usuario u = porVerificar(id);
        u.setEmailVerificado(true);
        auditoria.registrar(actual.get(), "CORREO_VERIFICADO_MANUAL", "Paciente #" + u.getId() + " · " + u.getEmail());
        return UsuarioDto.of(u);
    }

    private Usuario porVerificar(Long id) {
        Usuario u = buscar(id);
        if (u.getRol() != Rol.PACIENTE) throw error(HttpStatus.CONFLICT, "Solo se aplica a pacientes");
        if (u.isEmailVerificado()) throw error(HttpStatus.CONFLICT, "Este paciente ya confirmó su correo");
        return u;
    }

    private void invitar(Usuario u) {
        String t = tokens.emitir(u, TokenCuenta.Tipo.INVITACION);
        String rol = switch (u.getRol()) { case MEDICO -> "médico especialista"; case ADMIN -> "administrador"; default -> "personal del laboratorio"; };
        correo.enviar(u.getEmail(), "Invitación al portal del laboratorio", "Te damos la bienvenida", "Hola, " + u.getNombreFirma() + ":",
                new String[]{"El Laboratorio Clínico Virgen de las Nieves creó tu cuenta de " + rol + " en su portal web.",
                        "Para activarla, crea tu contraseña personal. Nadie más la conocerá, ni siquiera el administrador."},
                "Crear mi contraseña", correo.url("/activar?token=" + t), "La invitación vence en 72 horas. Tu usuario es este correo.");
    }

    private Usuario buscar(Long id) {
        return usuarios.findById(id).orElseThrow(() -> error(HttpStatus.NOT_FOUND, "Usuario no encontrado"));
    }

    private static String vacio(String s) {
        return s == null || s.isBlank() ? null : s.trim();
    }

    private static ResponseStatusException error(HttpStatus s, String m) {
        return new ResponseStatusException(s, m);
    }
}
