package com.ejemplo.mspago.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

/** Captura del Yape (PNG limpio, sin metadatos). Tabla aparte para no leer la imagen al listar pagos. */
@Entity
@Table(name = "comprobante")
@Getter @Setter @NoArgsConstructor
public class Comprobante {

    @Id
    @Column(name = "pago_id")
    private Long pagoId;

    @Lob
    @Column(nullable = false, columnDefinition = "LONGBLOB")
    private byte[] imagen;
}
