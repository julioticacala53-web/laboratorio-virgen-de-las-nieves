package pe.labvn.cita;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import pe.labvn.analisis.Analisis;
import pe.labvn.pago.Pago;
import pe.labvn.usuario.Usuario;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

@Entity
@Table(name = "cita")
@Getter @Setter @NoArgsConstructor
public class Cita {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 20)
    private String codigo;

    @Column(name = "codigo_muestra", unique = true, length = 20)
    private String codigoMuestra;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "paciente_id")
    private Usuario paciente;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "medico_id")
    private Usuario medico;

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

    @ManyToMany
    @JoinTable(name = "cita_analisis",
            joinColumns = @JoinColumn(name = "cita_id"),
            inverseJoinColumns = @JoinColumn(name = "analisis_id"))
    @OrderBy("id")
    private Set<Analisis> analisis = new LinkedHashSet<>();

    @OneToMany(mappedBy = "cita", cascade = CascadeType.PERSIST)
    @OrderBy("id")
    private List<CitaEvento> eventos = new ArrayList<>();

    @OneToOne(mappedBy = "cita", fetch = FetchType.LAZY)
    private Pago pago;

    /** Agrega un evento al historial y cambia el estado. */
    public void registrar(EstadoCita nuevo, Usuario quien, String nota) {
        this.estado = nuevo;
        CitaEvento e = new CitaEvento();
        e.setCita(this);
        e.setEstado(nuevo);
        e.setUsuarioId(quien == null ? null : quien.getId());
        e.setUsuarioNombre(quien == null ? "Sistema" : quien.getNombreFirma());
        e.setNota(nota);
        eventos.add(e);
    }
}
