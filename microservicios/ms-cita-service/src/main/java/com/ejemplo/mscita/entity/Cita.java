package com.ejemplo.mscita.entity;

import com.ejemplo.mscita.dto.AnalisisDto;
import com.ejemplo.mscita.dto.PagoDto;
import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/**
 * Cita de toma de muestra. El paciente, el médico, los análisis y el pago viven en otros microservicios:
 * aquí se guardan sus ids (no son FK) y los datos completos se obtienen con OpenFeign (campos @Transient).
 * Del paciente y del médico se guarda además una copia de sus datos al reservar/asignar, para listar y buscar rápido.
 */
@Entity
@Table(name = "cita", indexes = {
        @Index(name = "idx_cita_paciente", columnList = "paciente_id"),
        @Index(name = "idx_cita_fecha", columnList = "fecha_hora"),
        @Index(name = "idx_cita_medico", columnList = "medico_id")})
@Getter @Setter @NoArgsConstructor
public class Cita {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 20)
    private String codigo;

    @Column(name = "codigo_muestra", unique = true, length = 20)
    private String codigoMuestra;

    // ---- Paciente (ms-usuario-service) ----
    @Column(name = "paciente_id", nullable = false)
    private Long pacienteId;
    @Column(name = "paciente_nombres", nullable = false, length = 80)
    private String pacienteNombres;
    @Column(name = "paciente_apellidos", nullable = false, length = 80)
    private String pacienteApellidos;
    @Column(name = "paciente_dni", length = 8)
    private String pacienteDni;
    @Column(name = "paciente_email", nullable = false, length = 120)
    private String pacienteEmail;
    @Column(name = "paciente_celular", length = 9)
    private String pacienteCelular;
    @Column(name = "paciente_nacimiento")
    private LocalDate pacienteNacimiento;
    @Column(name = "paciente_sexo", length = 1)
    private String pacienteSexo;

    // ---- Médico asignado (ms-usuario-service) ----
    @Column(name = "medico_id")
    private Long medicoId;
    @Column(name = "medico_nombre", length = 170)
    private String medicoNombre;
    @Column(name = "medico_email", length = 120)
    private String medicoEmail;
    @Column(name = "medico_cmp", length = 6)
    private String medicoCmp;

    @Column(name = "medico_solicitante", length = 120)
    private String medicoSolicitante;

    @Column(name = "fecha_hora", nullable = false)
    private LocalDateTime fechaHora;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private Modalidad modalidad;

    @Column(length = 200)
    private String direccion;

    @Column(name = "tiene_orden", nullable = false)
    private boolean tieneOrden;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private EstadoCita estado = EstadoCita.PENDIENTE;

    @Column(nullable = false, precision = 10, scale = 2)
    private BigDecimal total;

    @Column(name = "creada_en", nullable = false)
    private LocalDateTime creadaEn = LocalDateTime.now();

    // ---- Análisis (ms-analisis-service) ----
    @ElementCollection
    @CollectionTable(name = "cita_analisis", joinColumns = @JoinColumn(name = "cita_id"))
    @Column(name = "analisis_id")
    @OrderBy
    private List<Long> analisisIds = new ArrayList<>();

    @Transient
    private List<AnalisisDto> analisis = new ArrayList<>();   // se llena con Feign, no se guarda

    // ---- Pago (ms-pago-service) ----
    @Transient
    private PagoDto pago;                                     // se llena con Feign, no se guarda

    @OneToMany(mappedBy = "cita", cascade = CascadeType.PERSIST)
    @OrderBy("id")
    private List<CitaEvento> eventos = new ArrayList<>();

    public String getPacienteNombreCompleto() {
        return pacienteNombres + " " + pacienteApellidos;
    }

    /** Agrega un evento al historial y cambia el estado. */
    public void registrar(EstadoCita nuevo, Long usuarioId, String usuarioNombre, String nota) {
        this.estado = nuevo;
        CitaEvento e = new CitaEvento();
        e.setCita(this);
        e.setEstado(nuevo);
        e.setUsuarioId(usuarioId);
        e.setUsuarioNombre(usuarioNombre == null ? "Sistema" : usuarioNombre);
        e.setNota(nota);
        eventos.add(e);
    }
}
