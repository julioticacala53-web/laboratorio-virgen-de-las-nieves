package com.ejemplo.msanalisis.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.math.BigDecimal;

@Entity
@Table(name = "analisis")
@Getter @Setter @NoArgsConstructor
public class Analisis {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 20)
    private String codigo;

    @Column(nullable = false, length = 120)
    private String nombre;

    @Column(nullable = false, length = 60)
    private String categoria;

    @Column(nullable = false, precision = 10, scale = 2)
    private BigDecimal precio;

    @Column(nullable = false, length = 40)
    private String entrega;

    @Column(nullable = false, length = 160)
    private String preparacion;

    @Column(name = "ayuno_horas", nullable = false)
    private int ayunoHoras;

    @Column(name = "requiere_orden", nullable = false)
    private boolean requiereOrden;

    @Column(nullable = false)
    private boolean activo = true;

    @OneToMany(mappedBy = "analisis", cascade = CascadeType.ALL, orphanRemoval = true)
    @OrderBy("orden")
    private java.util.List<Parametro> parametros = new java.util.ArrayList<>();
}
