package com.ejemplo.msanalisis.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.math.BigDecimal;

/** Parámetro medido por un análisis, con su rango de referencia. */
@Entity
@Table(name = "analisis_parametro")
@Getter @Setter @NoArgsConstructor
public class Parametro {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "analisis_id")
    private Analisis analisis;

    @Column(nullable = false)
    private int orden;

    @Column(nullable = false, length = 100)
    private String nombre;

    @Column(nullable = false, length = 30)
    private String unidad;

    @Column(name = "ref_min", precision = 12, scale = 3)
    private BigDecimal refMin;

    @Column(name = "ref_max", precision = 12, scale = 3)
    private BigDecimal refMax;
}
