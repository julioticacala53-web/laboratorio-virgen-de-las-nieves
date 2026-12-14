package com.ejemplo.mspago.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * Pago de una cita. La cita vive en ms-cita-service: aquí solo se guarda su id (citaId, sin FK).
 * La captura del comprobante va en otra tabla (Comprobante) y se lee solo cuando se pide.
 */
@Entity
@Table(name = "pago", indexes = @Index(name = "idx_pago_estado", columnList = "estado"))
@Getter @Setter @NoArgsConstructor
public class Pago {
    public enum Metodo { YAPE, PLIN, TRANSFERENCIA, SEDE }

    /** Métodos que el paciente paga por su cuenta y luego reporta con el número de operación. */
    public static final java.util.Set<Metodo> EN_LINEA = java.util.EnumSet.of(Metodo.YAPE, Metodo.PLIN, Metodo.TRANSFERENCIA);
    public enum Estado { PENDIENTE, POR_CONFIRMAR, CONFIRMADO, RECHAZADO }

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "cita_id", nullable = false, unique = true)
    private Long citaId;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 15)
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

    /** Banco desde el que se hizo la transferencia (solo TRANSFERENCIA). */
    @Column(name = "banco_origen", length = 40)
    private String bancoOrigen;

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
