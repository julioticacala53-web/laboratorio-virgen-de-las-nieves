package pe.labvn.pago;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.cita.Cita;
import pe.labvn.cita.CitaDtos.CitaDto;
import pe.labvn.cita.CitaRepository;
import pe.labvn.cita.EstadoCita;
import pe.labvn.common.Imagenes;
import pe.labvn.correo.CorreoService;
import pe.labvn.usuario.Usuario;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

/**
 * Pago con Yape a número personal: el paciente paga desde su app y reporta el número de operación;
 * el personal lo confirma contra las notificaciones de Yape. Un número de operación no se puede usar dos veces.
 */
@Service
@RequiredArgsConstructor
public class PagoService {

    private final PagoRepository pagos;
    private final CitaRepository citas;
    private final JdbcTemplate jdbc;
    private final AuditoriaService auditoria;
    private final CorreoService correo;
    private final ConfiguracionService config;

    @Transactional
    public CitaDto reportarYape(Usuario paciente, Long citaId, String operacion, String celular, MultipartFile captura) {
        Cita c = citas.findById(citaId).filter(x -> x.getPaciente().getId().equals(paciente.getId()))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        if (c.getEstado() == EstadoCita.CANCELADA) throw new ResponseStatusException(HttpStatus.CONFLICT, "La cita está cancelada");
        if (config.yape().numero() == null) throw new ResponseStatusException(HttpStatus.CONFLICT, "El pago con Yape no está disponible por ahora. Paga en la sede.");
        Pago p = c.getPago();
        if (p.getEstado() == Pago.Estado.CONFIRMADO) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este pago ya fue confirmado");
        String op = operacion == null ? "" : operacion.replaceAll("\\s", "");
        if (!op.matches("^[0-9]{6,12}$")) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "El número de operación tiene entre 6 y 12 dígitos (lo ves en el detalle del Yape)");
        if (celular == null || !celular.matches("^9[0-9]{8}$")) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Escribe el celular desde el que yapeaste (9 dígitos)");
        if (!op.equals(p.getOperacion()) && pagos.existsByOperacion(op))
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Ese número de operación ya fue registrado");
        byte[] img = captura == null || captura.isEmpty() ? null : Imagenes.limpiar(captura);

        p.setMetodo(Pago.Metodo.YAPE);
        p.setOperacion(op);
        p.setCelularPagador(celular);
        p.setEstado(Pago.Estado.POR_CONFIRMAR);
        p.setReportadoEn(LocalDateTime.now());
        p.setMotivoRechazo(null);
        p.setComprobanteTipo(img == null ? null : "image/png");
        pagos.saveAndFlush(p);
        jdbc.update("UPDATE pago SET comprobante = ? WHERE id = ?", img, p.getId());
        auditoria.registrar(paciente, "PAGO_REPORTADO", c.getCodigo() + " · Yape op. " + op + " · S/ " + p.getMonto());
        return CitaDto.of(c);
    }

    @Transactional(readOnly = true)
    public List<CitaDto> porConfirmar() {
        return pagos.findByEstadoInOrderByReportadoEnAsc(List.of(Pago.Estado.POR_CONFIRMAR)).stream().map(p -> CitaDto.of(p.getCita())).toList();
    }

    public Optional<byte[]> comprobante(Long citaId) {
        return jdbc.query("SELECT comprobante FROM pago WHERE cita_id = ? AND comprobante IS NOT NULL", (rs, i) -> rs.getBytes(1), citaId).stream().findFirst();
    }

    @Transactional
    public CitaDto revisar(Long citaId, boolean aprobar, String motivo, Usuario quien) {
        Pago p = pagos.findByCitaId(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Pago no encontrado"));
        if (p.getEstado() != Pago.Estado.POR_CONFIRMAR) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este pago no está pendiente de revisión");
        if (!aprobar && (motivo == null || motivo.isBlank())) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Indica el motivo del rechazo");
        Cita c = p.getCita();
        p.setEstado(aprobar ? Pago.Estado.CONFIRMADO : Pago.Estado.RECHAZADO);
        p.setRevisadoPor(quien.getNombreFirma());
        p.setRevisadoEn(LocalDateTime.now());
        p.setMotivoRechazo(aprobar ? null : motivo.trim());
        auditoria.registrar(quien, aprobar ? "PAGO_CONFIRMADO" : "PAGO_RECHAZADO", c.getCodigo() + " · op. " + p.getOperacion() + (aprobar ? "" : " · " + motivo));
        Usuario pac = c.getPaciente();
        if (aprobar) {
            correo.enviar(pac.getEmail(), "Pago confirmado " + c.getCodigo(), "Recibimos tu pago", "Hola, " + pac.getNombres() + ":",
                    new String[]{"Confirmamos tu pago con Yape de S/ " + p.getMonto() + " para la cita " + c.getCodigo() + " (operación " + p.getOperacion() + ").",
                            "Solo te falta asistir a tu cita. ¡Te esperamos!"}, "Ver mi cita", correo.url("/paciente"), null);
        } else {
            correo.enviar(pac.getEmail(), "Revisa tu pago " + c.getCodigo(), "No pudimos confirmar tu pago", "Hola, " + pac.getNombres() + ":",
                    new String[]{"No encontramos el Yape con operación " + p.getOperacion() + " por S/ " + p.getMonto() + ".", "Motivo: " + motivo.trim(),
                            "Puedes volver a registrar el número de operación correcto o pagar en la sede."}, "Revisar mi pago", correo.url("/paciente"), null);
        }
        return CitaDto.of(c);
    }
}
