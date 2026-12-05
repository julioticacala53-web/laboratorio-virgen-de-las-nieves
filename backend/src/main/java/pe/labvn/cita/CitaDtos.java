package pe.labvn.cita;

import jakarta.validation.constraints.*;
import pe.labvn.analisis.AnalisisDto;
import pe.labvn.pago.Pago;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.LocalDate;
import java.util.List;

public final class CitaDtos {
    private CitaDtos() {}

    public record NuevaCita(
            @NotEmpty(message = "Elige al menos un análisis") @Size(max = 10, message = "Máximo 10 análisis por cita") List<Long> analisisIds,
            @NotNull Modalidad modalidad,
            @NotNull @Future(message = "La fecha debe ser futura") LocalDateTime fechaHora,
            @Size(max = 200) String direccion,
            @Size(max = 120) String medicoSolicitante,
            boolean tieneOrden,
            @NotNull(message = "Elige cómo vas a pagar") Pago.Metodo metodoPago) {}

    public record CambioEstado(@NotNull EstadoCita estado, @Size(max = 300) String nota, boolean cobroEnSede) {}
    public record AsignarMedico(Long medicoId) {}

    public record PagoDto(String metodo, String estado, BigDecimal monto, String operacion, String celularPagador,
                          boolean tieneComprobante, LocalDateTime reportadoEn, String revisadoPor, LocalDateTime revisadoEn, String motivoRechazo) {
        public static PagoDto of(Pago p) {
            if (p == null) return null;
            return new PagoDto(p.getMetodo().name(), p.getEstado().name(), p.getMonto(), p.getOperacion(), p.getCelularPagador(),
                    p.getComprobanteTipo() != null, p.getReportadoEn(), p.getRevisadoPor(), p.getRevisadoEn(), p.getMotivoRechazo());
        }
    }

    public record EventoDto(String estado, String etiqueta, String usuario, String nota, LocalDateTime fecha) {
        static EventoDto of(CitaEvento e) {
            return new EventoDto(e.getEstado().name(), e.getEstado().etiqueta, e.getUsuarioNombre(), e.getNota(), e.getFecha());
        }
    }

    public record CitaDto(Long id, String codigo, String codigoMuestra, LocalDateTime fechaHora, Modalidad modalidad, String direccion,
                          EstadoCita estado, BigDecimal total, Long pacienteId, String paciente, String dniPaciente, String celularPaciente,
                          Long medicoId, String medico, String medicoSolicitante, boolean tieneOrden,
                          List<AnalisisDto> analisis, PagoDto pago, List<EventoDto> eventos) {
        public static CitaDto of(Cita c) {
            return of(c, false);
        }

        public static CitaDto of(Cita c, boolean conEventos) {
            return new CitaDto(c.getId(), c.getCodigo(), c.getCodigoMuestra(), c.getFechaHora(), c.getModalidad(), c.getDireccion(),
                    c.getEstado(), c.getTotal(), c.getPaciente().getId(), c.getPaciente().getNombreCompleto(), c.getPaciente().getDni(),
                    c.getPaciente().getCelular(),
                    c.getMedico() == null ? null : c.getMedico().getId(), c.getMedico() == null ? null : c.getMedico().getNombreFirma(),
                    c.getMedicoSolicitante(), c.isTieneOrden(),
                    c.getAnalisis().stream().map(AnalisisDto::of).toList(), PagoDto.of(c.getPago()),
                    conEventos ? c.getEventos().stream().map(EventoDto::of).toList() : null);
        }
    }

    public record DiaDto(LocalDate fecha, long citas) {}
    public record ResumenDto(long citasHoy, long porRecibir, long enLaboratorio, long porValidar, long pagosPorConfirmar,
                             long publicadasHoy, long domicilio, BigDecimal ingresosHoy, List<DiaDto> semana) {}

    public record PacienteDto(Long id, String nombre, String dni, String email, String celular, LocalDate fechaNacimiento,
                              String sexo, boolean verificado, boolean activo, long citas) {}
}
