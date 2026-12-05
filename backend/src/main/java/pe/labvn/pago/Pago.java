package pe.labvn.pago;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import pe.labvn.cita.Cita;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/** Pago de una cita. La captura del comprobante se guarda aparte (columna BYTEA) y se lee solo cuando se pide. */
@Entity
@Table(name = "pago")
@Getter @Setter @NoArgsConstructor
public class Pago {
    public enum Metodo { YAPE, SEDE }
    public enum Estado { PENDIENTE, POR_CONFIRMAR, CONFIRMADO, RECHAZADO }

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @OneToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "cita_id", unique = true)
    private Cita cita;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 10)
    private Metodo metodo;

    @Column(nullable = false, precision = 10, scale = 2)
    private BigDecimal monto;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 15)
    private Estado estado = Estado.PENDIENTE;

    @Column(length = 20, unique = true)
    private String operacion;

    @Column(name = "celular_pagador", length = 9)
    private String celularPagador;

    @Column(name = "comprobante_tipo", length = 20)
    private String comprobanteTipo;

    @Column(name = "reportado_en")
    private LocalDateTime reportadoEn;

    @Column(name = "revisado_por", length = 170)
    private String revisadoPor;

    @Column(name = "revisado_en")
    private LocalDateTime revisadoEn;

    @Column(name = "motivo_rechazo", length = 200)
    private String motivoRechazo;
}
