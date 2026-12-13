package com.ejemplo.msresultado.entity;


import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/** Resultado de una cita. Primero se registra (borrador) y luego otro profesional lo valida y publica. */
@Entity
@Table(name = "resultado", indexes = @Index(name = "idx_resultado_paciente", columnList = "paciente_id"))
@Getter @Setter @NoArgsConstructor
public class Resultado {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // La cita y el paciente viven en ms-cita-service y ms-usuario-service: aquí solo sus ids (sin FK).
    @Column(name = "cita_id", nullable = false, unique = true)
    private Long citaId;

    @Column(name = "paciente_id", nullable = false)
    private Long pacienteId;

    /** Fecha de la toma (copia), para ordenar el historial del paciente sin consultar otro servicio. */
    @Column(name = "cita_fecha_hora", nullable = false)
    private LocalDateTime citaFechaHora;

    @Column(name = "registrado_por_id", nullable = false)
    private Long registradoPorId;

    @Column(name = "registrado_por", nullable = false, length = 170)
    private String registradoPor;

    @Column(name = "registrado_en", nullable = false)
    private LocalDateTime registradoEn;

    @Column(name = "validado_por_id")
    private Long validadoPorId;

    @Column(name = "validado_por", length = 170)
    private String validadoPor;

    @Column(name = "validado_cargo", length = 120)
    private String validadoCargo;

    @Column(name = "validado_en")
    private LocalDateTime validadoEn;

    @Column(name = "codigo_verificacion", length = 16, unique = true)
    private String codigoVerificacion;

    @Column(length = 500)
    private String observacion;

    @OneToMany(mappedBy = "resultado", cascade = CascadeType.ALL, orphanRemoval = true)
    @OrderBy("orden")
    private List<ResultadoItem> items = new ArrayList<>();

    public void agregar(ResultadoItem item) {
        item.setResultado(this);
        item.setOrden(items.size() + 1);
        items.add(item);
    }

    public boolean validado() {
        return validadoEn != null;
    }
}
