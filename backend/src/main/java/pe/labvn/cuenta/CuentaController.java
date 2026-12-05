package pe.labvn.cuenta;

import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import pe.labvn.auditoria.Auditoria;
import pe.labvn.auditoria.AuditoriaRepository;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.auth.AuthDtos.Perfil;
import pe.labvn.auth.PoliticaClave;
import pe.labvn.auth.SesionService;
import pe.labvn.cita.CitaDtos.CitaDto;
import pe.labvn.cita.CitaService;
import pe.labvn.common.UsuarioActual;
import pe.labvn.correo.CorreoService;
import pe.labvn.usuario.Rol;
import pe.labvn.usuario.Usuario;
import pe.labvn.usuario.UsuarioRepository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

/** "Mi cuenta": datos, contraseña, sesiones y derechos ARCO (Ley 29733). */
@RestController
@RequestMapping("/api/cuenta")
@RequiredArgsConstructor
public class CuentaController {

    private final UsuarioActual actual;
    private final UsuarioRepository usuarios;
    private final PasswordEncoder encoder;
    private final SesionService sesion;
    private final AuditoriaService auditoria;
    private final AuditoriaRepository auditoriaRepo;
    private final CorreoService correo;
    private final CitaService citas;

    public record Datos(@Pattern(regexp = "^9[0-9]{8}$", message = "El celular debe tener 9 dígitos y empezar con 9") String celular) {}
    public record CambioClave(@NotBlank String actual, @NotBlank String nueva) {}
    public record Actividad(String accion, String detalle, String ip, LocalDateTime fecha) {}

    @PutMapping("/datos")
    @Transactional
    public Perfil datos(@Valid @RequestBody Datos d) {
        Usuario u = usuarios.findById(actual.get().getId()).orElseThrow();
        u.setCelular(d.celular());
        auditoria.registrar(u, "DATOS_ACTUALIZADOS", "Celular");
        return Perfil.of(u);
    }

    @PostMapping("/clave")
    @Transactional
    public Perfil clave(@Valid @RequestBody CambioClave c, HttpServletResponse res) {
        Usuario u = usuarios.findById(actual.get().getId()).orElseThrow();
        if (!encoder.matches(c.actual(), u.getPassword())) {
            auditoria.registrar(u, "CLAVE_CAMBIO_FALLIDO", "Contraseña actual incorrecta");
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Tu contraseña actual no es correcta");
        }
        if (encoder.matches(c.nueva(), u.getPassword())) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "La nueva contraseña debe ser distinta a la actual");
        PoliticaClave.validar(c.nueva(), u.getEmail(), u.getDni());
        u.setPassword(encoder.encode(c.nueva()));
        u.setVersionSesion(u.getVersionSesion() + 1);
        sesion.abrir(u, res);
        auditoria.registrar(u, "CLAVE_CAMBIADA", null);
        correo.enviar(u.getEmail(), "Tu contraseña fue cambiada", "Contraseña cambiada", "Hola, " + u.getNombres() + ":",
                new String[]{"La contraseña de tu cuenta se cambió y cerramos las sesiones abiertas en otros dispositivos."},
                null, null, "Si no fuiste tú, restablécela de inmediato con «¿Olvidaste tu contraseña?».");
        return Perfil.of(u);
    }

    @PostMapping("/cerrar-sesiones")
    @Transactional
    public Map<String, String> cerrarSesiones(HttpServletResponse res) {
        Usuario u = usuarios.findById(actual.get().getId()).orElseThrow();
        u.setVersionSesion(u.getVersionSesion() + 1);
        sesion.abrir(u, res);
        auditoria.registrar(u, "SESIONES_CERRADAS", "Cerró la sesión en los demás dispositivos");
        return Map.of("mensaje", "Cerramos tu sesión en todos los demás dispositivos");
    }

    @GetMapping("/actividad")
    public List<Actividad> actividad() {
        Usuario u = actual.get();
        return auditoriaRepo.buscar("", u.getEmail(), PageRequest.of(0, 40)).stream()
                .filter(a -> u.getId().equals(a.getUsuarioId()) || (a.getUsuarioId() == null && u.getEmail().equals(a.getUsuarioEmail())))
                .limit(15).map((Auditoria a) -> new Actividad(a.getAccion(), a.getDetalle(), a.getIp(), a.getFecha())).toList();
    }

    /** Derecho de acceso (Ley 29733): descarga de todos los datos personales que guardamos del usuario. */
    @GetMapping("/mis-datos")
    public Map<String, Object> misDatos() {
        Usuario u = actual.get();
        auditoria.registrar(u, "DATOS_EXPORTADOS", null);
        List<CitaDto> lista = u.getRol() == Rol.PACIENTE ? citas.delPaciente(u) : List.of();
        return Map.of("exportadoEn", LocalDateTime.now(), "perfil", Perfil.of(u), "citas", lista,
                "nota", "Los resultados validados se conservan según la NTS N° 139-MINSA/2018/DGAIN aunque dejes de usar el portal.");
    }
}
