package com.ejemplo.mscita.dto;

import com.ejemplo.mscita.entity.Cita;
import com.ejemplo.mscita.entity.CitaEvento;
import com.ejemplo.mscita.entity.EstadoCita;
import com.ejemplo.mscita.entity.Modalidad;
import jakarta.validation.constraints.*;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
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
            @NotNull(message = "Elige cómo vas a pagar") @Pattern(regexp = "^(YAPE|PLIN|TRANSFERENCIA|SEDE)$", message = "Elige cómo vas a pagar") String metodoPago) {}

    public record CambioEstado(@NotNull EstadoCita estado, @Size(max = 300) String nota, Boolean cobroEnSede) {}

    public record AsignarMedico(Long medicoId) {}

    /** Evento que registra otro microservicio (ms-resultado-service) al cargar, validar o devolver un resultado. */
    public record NuevoEvento(@NotNull EstadoCita estado, Long usuarioId, @Size(max = 170) String usuarioNombre, @Size(max = 300) String nota) {}

    public record EventoDto(String estado, String etiqueta, String usuario, String nota, LocalDateTime fecha) {
        static EventoDto of(CitaEvento e) {
            return new EventoDto(e.getEstado().name(), e.getEstado().etiqueta, e.getUsuarioNombre(), e.getNota(), e.getFecha());
        }
    }

    /**
     * Misma forma JSON que en el monolito (el frontend no cambia). Se agregan los datos del paciente y del médico
     * que necesitan pago y resultado (correo, nombres, nacimiento, sexo).
     */
    public record CitaDto(Long id, String codigo, String codigoMuestra, LocalDateTime fechaHora, Modalidad modalidad, String direccion,
                          EstadoCita estado, BigDecimal total, Long pacienteId, String paciente, String dniPaciente, String celularPaciente,
                          Long medicoId, String medico, String medicoSolicitante, boolean tieneOrden,
                          List<AnalisisDto> analisis, PagoDto pago, List<EventoDto> eventos,
                          String pacienteNombres, String pacienteEmail, LocalDate pacienteNacimiento, String pacienteSexo,
                          String medicoEmail, String medicoCmp) {

        public static CitaDto of(Cita c) {
            return of(c, false);
        }

        public static CitaDto of(Cita c, boolean conEventos) {
            return new CitaDto(c.getId(), c.getCodigo(), c.getCodigoMuestra(), c.getFechaHora(), c.getModalidad(), c.getDireccion(),
                    c.getEstado(), c.getTotal(), c.getPacienteId(), c.getPacienteNombreCompleto(), c.getPacienteDni(),
                    c.getPacienteCelular(), c.getMedicoId(), c.getMedicoNombre(), c.getMedicoSolicitante(), c.isTieneOrden(),
                    c.getAnalisis().stream().map(AnalisisDto::sinParametros).toList(), c.getPago(),
                    conEventos ? c.getEventos().stream().map(EventoDto::of).toList() : null,
                    c.getPacienteNombres(), c.getPacienteEmail(), c.getPacienteNacimiento(), c.getPacienteSexo(),
                    c.getMedicoEmail(), c.getMedicoCmp());
        }
    }

    public record DiaDto(LocalDate fecha, long citas) {}

    public record ResumenDto(long citasHoy, long porRecibir, long enLaboratorio, long porValidar, long pagosPorConfirmar,
                             long publicadasHoy, long domicilio, BigDecimal ingresosHoy, List<DiaDto> semana) {}

    /** Lo que se envía a ms-pago-service al reservar. */
    public record PagoNuevo(Long citaId, String metodo, BigDecimal monto) {}

    /** Cobro en la sede al recibir la muestra (lo registra ms-pago-service). */
    public record CobroSede(Long usuarioId, String usuarioEmail, String usuarioNombre, String codigoCita) {}
}
