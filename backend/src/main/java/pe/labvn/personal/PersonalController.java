package pe.labvn.personal;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Size;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.cita.CitaDtos.*;
import pe.labvn.cita.CitaRepository;
import pe.labvn.cita.CitaService;
import pe.labvn.cita.EstadoCita;
import pe.labvn.common.UsuarioActual;
import pe.labvn.pago.PagoService;
import pe.labvn.resultado.Descargas;
import pe.labvn.resultado.InformeService;
import pe.labvn.resultado.ResultadoDtos.*;
import pe.labvn.resultado.ResultadoService;
import pe.labvn.usuario.Rol;
import pe.labvn.usuario.Usuario;
import pe.labvn.usuario.UsuarioRepository;

import java.time.LocalDate;
import java.util.List;

/** Panel del personal técnico/administrativo (también lo usa el administrador). */
@RestController
@RequestMapping("/api/personal")
@RequiredArgsConstructor
public class PersonalController {

    private final CitaService citas;
    private final CitaRepository citaRepo;
    private final ResultadoService resultados;
    private final InformeService informes;
    private final PagoService pagos;
    private final UsuarioRepository usuarios;
    private final UsuarioActual actual;
    private final AuditoriaService auditoria;

    @GetMapping("/resumen")
    public ResumenDto resumen() {
        return citas.resumen(LocalDate.now());
    }

    @GetMapping("/citas")
    public List<CitaDto> delDia(@RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate fecha) {
        return citas.delDia(fecha == null ? LocalDate.now() : fecha);
    }

    /** Bandeja de trabajo: muestras en laboratorio y resultados por validar, de cualquier fecha. */
    @GetMapping("/bandeja")
    public List<CitaDto> bandeja() {
        return citas.porEstados(List.of(EstadoCita.RECIBIDA, EstadoCita.EN_ANALISIS, EstadoCita.EN_VALIDACION));
    }

    @GetMapping("/citas/{id}")
    public CitaDto detalle(@PathVariable Long id) {
        return citas.detalle(id);
    }

    @PatchMapping("/citas/{id}/estado")
    public CitaDto estado(@PathVariable Long id, @Valid @RequestBody CambioEstado req) {
        return citas.cambiarEstado(id, req, actual.get());
    }

    @PatchMapping("/citas/{id}/medico")
    public CitaDto medico(@PathVariable Long id, @RequestBody AsignarMedico req) {
        return citas.asignarMedico(id, req.medicoId(), actual.get());
    }

    @GetMapping("/citas/{id}/plantilla")
    public Plantilla plantilla(@PathVariable Long id) {
        return resultados.plantilla(id);
    }

    @PutMapping("/citas/{id}/resultado")
    public InformeDto resultado(@PathVariable Long id, @Valid @RequestBody NuevoResultado req) {
        return resultados.registrar(id, req, actual.get());
    }

    @PostMapping("/citas/{id}/validar")
    public InformeDto validar(@PathVariable Long id) {
        return resultados.validar(id, actual.get());
    }

    @PostMapping("/citas/{id}/devolver")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void devolver(@PathVariable Long id, @Valid @RequestBody Nota req) {
        resultados.devolver(id, req.nota(), actual.get());
    }

    @GetMapping("/resultados/{citaId}")
    public InformeDto informe(@PathVariable Long citaId) {
        return resultados.informe(citaId, actual.get());
    }

    @GetMapping("/resultados/{citaId}/pdf")
    public ResponseEntity<byte[]> pdf(@PathVariable Long citaId) {
        return informes.pdf(citaId, actual.get());
    }

    // ---------- Pagos ----------

    @GetMapping("/pagos")
    public List<CitaDto> pagosPorConfirmar() {
        return pagos.porConfirmar();
    }

    @GetMapping("/pagos/{citaId}/comprobante")
    public ResponseEntity<byte[]> comprobante(@PathVariable Long citaId) {
        return pagos.comprobante(citaId).map(b -> Descargas.png(b, true)).orElse(ResponseEntity.notFound().build());
    }

    public record Revision(boolean aprobar, @Size(max = 200) String motivo) {}

    @PostMapping("/pagos/{citaId}/revision")
    public CitaDto revisar(@PathVariable Long citaId, @Valid @RequestBody Revision req) {
        return pagos.revisar(citaId, req.aprobar(), req.motivo(), actual.get());
    }

    // ---------- Pacientes y médicos ----------

    @GetMapping("/pacientes")
    @Transactional(readOnly = true)
    public List<PacienteDto> pacientes(@RequestParam(defaultValue = "") String q) {
        String f = q.trim().toLowerCase();
        if (f.length() < 2) return usuarios.buscar(List.of(Rol.PACIENTE), "").stream().limit(30).map(this::paciente).toList();
        return usuarios.buscar(List.of(Rol.PACIENTE), f).stream().limit(50).map(this::paciente).toList();
    }

    @GetMapping("/pacientes/{id}")
    @Transactional(readOnly = true)
    public List<CitaDto> citasDePaciente(@PathVariable Long id) {
        Usuario p = usuarios.findById(id).filter(u -> u.getRol() == Rol.PACIENTE)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Paciente no encontrado"));
        auditoria.registrar(actual.get(), "HISTORIAL_CONSULTADO", "Paciente DNI " + p.getDni());
        return citaRepo.findByPacienteIdOrderByFechaHoraDesc(id).stream().map(CitaDto::of).toList();
    }

    private PacienteDto paciente(Usuario u) {
        return new PacienteDto(u.getId(), u.getNombreCompleto(), u.getDni(), u.getEmail(), u.getCelular(), u.getFechaNacimiento(),
                u.getSexo(), u.isEmailVerificado(), u.isActivo(), citaRepo.countByPacienteId(u.getId()));
    }

    public record MedicoDto(Long id, String nombre, String cmp, String especialidad) {}

    @GetMapping("/medicos")
    public List<MedicoDto> medicos() {
        return usuarios.findByRolAndActivoTrueOrderByApellidosAsc(Rol.MEDICO).stream()
                .filter(Usuario::isEmailVerificado)
                .map(m -> new MedicoDto(m.getId(), m.getNombreFirma(), m.getCmp(), m.getEspecialidad())).toList();
    }

}
