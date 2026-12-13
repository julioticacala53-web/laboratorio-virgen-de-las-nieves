package com.ejemplo.msauditoria.entity;

import jakarta.persistence.*;
import lombok.Getter;
import org.hibernate.annotations.Immutable;

import java.time.LocalDateTime;

/**
 * Bitácora (RF-01.3, RNF-03). Solo lectura desde Java: las filas se insertan con SQL para que
 * PostgreSQL calcule el hash encadenado (trigger trg_auditoria_hash, ver triggers.sql).
 */
@Entity
@Immutable
@Table(name = "auditoria", indexes = {
        @Index(name = "idx_auditoria_fecha", columnList = "fecha DESC"),
        @Index(name = "idx_auditoria_usuario", columnList = "usuario_id")})
@Getter
public class Auditoria {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private LocalDateTime fecha;

    @Column(name = "usuario_id")
    private Long usuarioId;

    @Column(name = "usuario_email", length = 120)
    private String usuarioEmail;

    @Column(nullable = false, length = 40)
    private String accion;

    @Column(length = 500)
    private String detalle;

    @Column(length = 45)
    private String ip;

    @Column(name = "hash_anterior", length = 64)
    private String hashAnterior;

    @Column(nullable = false, length = 64)
    private String hash;
}
