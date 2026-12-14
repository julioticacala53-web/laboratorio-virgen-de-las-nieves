package com.ejemplo.msusuario.controller;

import com.ejemplo.msusuario.comun.Auditar;
import com.ejemplo.msusuario.comun.CorreoService;
import com.ejemplo.msusuario.service.MisDatosPdf;
import com.ejemplo.msusuario.service.PoliticaClave;
import com.ejemplo.msusuario.entity.Rol;
import com.ejemplo.msusuario.service.SesionService;
import com.ejemplo.msusuario.entity.Usuario;
import com.ejemplo.msusuario.comun.UsuarioActual;
import com.ejemplo.msusuario.dto.Actividad;
import com.ejemplo.msusuario.dto.AuthDtos.Perfil;
import com.ejemplo.msusuario.feign.AuditoriaFeign;
import com.ejemplo.msusuario.feign.CitaFeign;
import com.ejemplo.msusuario.repository.UsuarioRepository;

import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.CacheControl;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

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
    private final Auditar auditoria;
    private final AuditoriaFeign auditoriaFeign;
    private final CorreoService correo;
    private final CitaFeign citaFeign;
    private final MisDatosPdf misDatosPdf;

    public record Datos(@Pattern(regexp = "^9[0-9]{8}$", message = "El celular debe tener 9 dígitos y empezar con 9") String celular) {}
    public record CambioClave(@NotBlank String actual, @NotBlank String nueva) {}
    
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
        return auditoriaFeign.actividad(u.getId(), u.getEmail());
    }

    /** Derecho de acceso (Ley 29733): descarga de todos los datos personales que guardamos del usuario. */
    @GetMapping("/mis-datos")
    public Map<String, Object> misDatos() {
        Usuario u = actual.get();
        auditoria.registrar(u, "DATOS_EXPORTADOS", null);
        List<Map<String, Object>> lista = u.getRol() == Rol.PACIENTE ? citaFeign.delPaciente(u.getId()) : List.of();
        return Map.of("exportadoEn", LocalDateTime.now(), "perfil", Perfil.of(u), "citas", lista,
                "nota", "Los resultados validados se conservan según la NTS N° 139-MINSA/2018/DGAIN aunque dejes de usar el portal.");
    }

    /** La misma información en un PDF legible (lo que descarga el botón «Descargar mis datos»). */
    @GetMapping("/mis-datos/pdf")
    public ResponseEntity<byte[]> misDatosPdf() {
        Usuario u = actual.get();
        // Si el servicio de citas no responde, el PDF lo dice en vez de afirmar que no hay citas.
        List<Map<String, Object>> citas = null;
        if (u.getRol() == Rol.PACIENTE) {
            try { citas = citaFeign.delPaciente(u.getId()); } catch (RuntimeException e) { citas = null; }
            if (citas == com.ejemplo.msusuario.feign.CitaFeignFallback.SIN_SERVICIO) citas = null;
        } else {
            citas = List.of();
        }
        byte[] pdf = misDatosPdf.generar(u, citas);
        auditoria.registrar(u, "DATOS_EXPORTADOS", "PDF");
        String nombre = "mis-datos-" + java.time.LocalDate.now() + ".pdf";
        return ResponseEntity.ok().contentType(MediaType.APPLICATION_PDF).cacheControl(CacheControl.noStore())
                .header(HttpHeaders.CONTENT_DISPOSITION, ContentDisposition.attachment().filename(nombre).build().toString())
                .body(pdf);
    }
}
