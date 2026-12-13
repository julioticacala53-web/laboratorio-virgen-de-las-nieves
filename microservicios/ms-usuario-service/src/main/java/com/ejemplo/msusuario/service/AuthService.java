package com.ejemplo.msusuario.service;

import com.ejemplo.msusuario.dto.AuthDtos.*;
import com.ejemplo.msusuario.entity.TokenCuenta.Tipo;
import com.ejemplo.msusuario.comun.Auditar;
import com.ejemplo.msusuario.dto.AuthDtos;
import com.ejemplo.msusuario.comun.CorreoService;
import com.ejemplo.msusuario.entity.Rol;
import com.ejemplo.msusuario.entity.Usuario;
import com.ejemplo.msusuario.repository.UsuarioRepository;

import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.Period;

@Service
@RequiredArgsConstructor
public class AuthService {

    static final int MAX_INTENTOS = 5;
    static final int MINUTOS_BLOQUEO = 15;
    public static final String MSG_REGISTRO = "Listo. Si los datos son correctos, te enviamos un correo para confirmar tu cuenta. Revisa tu bandeja de entrada y la carpeta de spam.";
    public static final String MSG_OLVIDE = "Si existe una cuenta con ese correo, te enviamos un enlace para crear una nueva contraseña. Vence en 30 minutos.";

    private final UsuarioRepository usuarios;
    private final PasswordEncoder encoder;
    private final TokenService tokens;
    private final SesionService sesion;
    private final CorreoService correo;
    private final Auditar auditoria;

    // Hash fijo para comparar aunque el correo no exista: el tiempo de respuesta no delata si la cuenta existe
    private String hashFalso;

    private String hashFalso() {
        if (hashFalso == null) hashFalso = encoder.encode("clave-inexistente-para-tiempo-constante-2026");
        return hashFalso;
    }

    @Transactional(noRollbackFor = ResponseStatusException.class)
    public Perfil login(Login req, HttpServletResponse res) {
        String email = AuthDtos.normalizarEmail(req.email());
        Usuario u = usuarios.findByEmail(email).orElse(null);
        if (u == null || u.getPassword() == null) {
            encoder.matches(req.password(), hashFalso());
            auditoria.registrar(null, email, "LOGIN_FALLIDO", "Correo no registrado o sin contraseña");
            throw credenciales();
        }
        if (u.bloqueado()) {
            auditoria.registrar(u, "LOGIN_BLOQUEADO", "Intento con la cuenta bloqueada temporalmente");
            throw new ResponseStatusException(HttpStatus.TOO_MANY_REQUESTS,
                    "Por seguridad bloqueamos el ingreso por " + MINUTOS_BLOQUEO + " minutos tras varios intentos fallidos. También puedes restablecer tu contraseña.");
        }
        if (!encoder.matches(req.password(), u.getPassword())) {
            u.setIntentosFallidos(u.getIntentosFallidos() + 1);
            if (u.getIntentosFallidos() >= MAX_INTENTOS) {
                u.setBloqueadoHasta(LocalDateTime.now().plusMinutes(MINUTOS_BLOQUEO));
                u.setIntentosFallidos(0);
                auditoria.registrar(u, "CUENTA_BLOQUEADA", MAX_INTENTOS + " contraseñas incorrectas seguidas");
            } else {
                auditoria.registrar(u, "LOGIN_FALLIDO", "Contraseña incorrecta (intento " + u.getIntentosFallidos() + ")");
            }
            throw credenciales();
        }
        if (!u.isActivo()) {
            auditoria.registrar(u, "LOGIN_FALLIDO", "Cuenta desactivada");
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Tu cuenta está desactivada. Comunícate con el laboratorio.");
        }
        if (!u.isEmailVerificado()) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "NO_VERIFICADO");
        }
        u.setIntentosFallidos(0);
        u.setBloqueadoHasta(null);
        u.setUltimoAcceso(LocalDateTime.now());
        sesion.abrir(u, res);
        auditoria.registrar(u, "LOGIN_OK", "Ingreso como " + u.getRol());
        return Perfil.of(u);
    }

    private static ResponseStatusException credenciales() {
        return new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Correo o contraseña incorrectos");
    }

    /** Registro de pacientes. La respuesta es la misma exista o no la cuenta (no revela quién está registrado). */
    @Transactional
    public void registrar(Registro r) {
        String email = AuthDtos.normalizarEmail(r.email());
        PoliticaClave.validar(r.password(), email, r.dni());
        int edad = Period.between(r.fechaNacimiento(), LocalDate.now()).getYears();
        if (edad > 120 || r.fechaNacimiento().isAfter(LocalDate.now()))
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "La fecha de nacimiento no es válida");
        if (edad < 18)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Los menores de edad se registran con la cuenta de su padre, madre o apoderado");

        Usuario existente = usuarios.findByEmail(email).orElse(null);
        if (existente != null) {
            if (existente.isEmailVerificado()) {
                correo.enviar(email, "Ya tienes una cuenta", "Ya tienes una cuenta con nosotros", "Hola, " + existente.getNombres() + ":",
                        new String[]{"Alguien (quizá tú) intentó crear una cuenta nueva con este correo, pero ya estás registrado.",
                                "Si olvidaste tu contraseña, puedes crear una nueva desde aquí:"},
                        "Restablecer contraseña", correo.url("/recuperar"), "Si no fuiste tú, no necesitas hacer nada.");
            } else if (tokens.recientes(existente, Tipo.VERIFICAR) < 3) {
                enviarVerificacion(existente);
            }
            auditoria.registrar(existente, "REGISTRO_DUPLICADO", "Intento de registro con un correo ya existente");
            return;
        }
        if (usuarios.existsByDni(r.dni())) {
            usuarios.findByDni(r.dni()).ifPresent(dueño -> {
                auditoria.registrar(dueño, "REGISTRO_DNI_DUPLICADO", "Intento de registro con su DNI y otro correo");
                correo.enviar(dueño.getEmail(), "Intento de registro con tu DNI", "Alguien usó tu DNI", "Hola, " + dueño.getNombres() + ":",
                        new String[]{"Se intentó crear una cuenta nueva con tu número de DNI y un correo distinto. No la creamos.",
                                "Si fuiste tú y ya no usas este correo, acércate a la sede con tu DNI para actualizarlo."},
                        null, null, "Si no fuiste tú, tu cuenta sigue protegida.");
            });
            return;
        }

        Usuario u = new Usuario();
        u.setEmail(email);
        u.setPassword(encoder.encode(r.password()));
        u.setNombres(AuthDtos.capitalizar(r.nombres()));
        u.setApellidos(AuthDtos.capitalizar(r.apellidos()));
        u.setDni(r.dni());
        u.setFechaNacimiento(r.fechaNacimiento());
        u.setSexo(r.sexo());
        u.setCelular(r.celular());
        u.setRol(Rol.PACIENTE);
        u.setAceptoTerminosEn(LocalDateTime.now());
        usuarios.save(u);
        auditoria.registrar(u, "REGISTRO", "Nueva cuenta de paciente");
        enviarVerificacion(u);
    }

    public void enviarVerificacion(Usuario u) {
        String t = tokens.emitir(u, Tipo.VERIFICAR);
        correo.enviar(u.getEmail(), "Confirma tu correo", "Confirma tu correo", "Hola, " + u.getNombres() + ":",
                new String[]{"Gracias por registrarte en el portal del Laboratorio Clínico Virgen de las Nieves.",
                        "Para activar tu cuenta y proteger tus resultados, confirma que este correo es tuyo:"},
                "Confirmar mi correo", correo.url("/confirmar?token=" + t), "El enlace vence en 24 horas.");
    }

    @Transactional
    public void verificar(String token) {
        Usuario u = tokens.consumir(token, Tipo.VERIFICAR);
        if (!u.isEmailVerificado()) {
            u.setEmailVerificado(true);
            auditoria.registrar(u, "CORREO_VERIFICADO", null);
        }
    }

    @Transactional
    public void reenviarVerificacion(String email) {
        usuarios.findByEmail(AuthDtos.normalizarEmail(email))
                .filter(u -> !u.isEmailVerificado() && u.getPassword() != null && u.isActivo())
                .filter(u -> tokens.recientes(u, Tipo.VERIFICAR) < 3)
                .ifPresent(this::enviarVerificacion);
    }

    @Transactional
    public void olvide(String email) {
        usuarios.findByEmail(AuthDtos.normalizarEmail(email)).filter(Usuario::isActivo).ifPresent(u -> {
            if (tokens.recientes(u, Tipo.RESTABLECER) >= 3) return;
            String t = tokens.emitir(u, Tipo.RESTABLECER);
            auditoria.registrar(u, "RECUPERACION_SOLICITADA", null);
            correo.enviar(u.getEmail(), "Restablece tu contraseña", "Crea una nueva contraseña", "Hola, " + u.getNombres() + ":",
                    new String[]{"Recibimos una solicitud para restablecer la contraseña de tu cuenta.",
                            "Nadie del laboratorio conoce ni puede ver tu contraseña: solo tú puedes crearla con este enlace."},
                    "Crear nueva contraseña", correo.url("/restablecer?token=" + t),
                    "El enlace vence en 30 minutos y solo funciona una vez. Si no lo pediste, ignora este correo.");
        });
    }

    /** Sirve para restablecer la contraseña y para activar cuentas creadas por el administrador (invitación). */
    @Transactional
    public Perfil crearClave(CrearClave req, HttpServletResponse res) {
        Usuario u = tokens.consumir(req.token(), Tipo.RESTABLECER, Tipo.INVITACION);
        PoliticaClave.validar(req.password(), u.getEmail(), u.getDni());
        boolean invitacion = u.getPassword() == null;
        u.setPassword(encoder.encode(req.password()));
        u.setEmailVerificado(true);       // demostró que controla el correo
        u.setIntentosFallidos(0);
        u.setBloqueadoHasta(null);
        u.setVersionSesion(u.getVersionSesion() + 1);   // cierra sesiones abiertas en otros equipos
        auditoria.registrar(u, invitacion ? "CUENTA_ACTIVADA" : "CLAVE_RESTABLECIDA", null);
        correo.enviar(u.getEmail(), "Tu contraseña fue actualizada", "Contraseña actualizada", "Hola, " + u.getNombres() + ":",
                new String[]{"La contraseña de tu cuenta se " + (invitacion ? "creó" : "cambió") + " correctamente."},
                null, null, "Si no fuiste tú, restablécela de inmediato desde la opción «¿Olvidaste tu contraseña?» y avísanos.");
        if (!u.isActivo()) return null;
        u.setUltimoAcceso(LocalDateTime.now());
        sesion.abrir(u, res);
        return Perfil.of(u);
    }
}
