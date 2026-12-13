package com.ejemplo.mspago.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

/** Datos de Yape del laboratorio (número, titular y QR) que edita el administrador. */
@Entity
@Table(name = "configuracion")
@Getter @Setter @NoArgsConstructor
public class Configuracion {

    @Id
    @Column(length = 40)
    private String clave;

    @Column(length = 500)
    private String texto;

    @Lob
    @Column(columnDefinition = "LONGBLOB")
    private byte[] binario;

    public Configuracion(String clave) {
        this.clave = clave;
    }
}
