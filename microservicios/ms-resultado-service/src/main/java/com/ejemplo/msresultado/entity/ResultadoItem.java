package com.ejemplo.msresultado.entity;


import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.math.BigDecimal;

@Entity
@Table(name = "resultado_item")
@Getter @Setter @NoArgsConstructor
public class ResultadoItem {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "resultado_id")
    private Resultado resultado;

    @Column(nullable = false)
    private int orden;

    @Column(nullable = false, length = 100)
    private String prueba;

    @Column(nullable = false, precision = 12, scale = 3)
    private BigDecimal valor;

    @Column(nullable = false, length = 30)
    private String unidad;

    @Column(name = "ref_min", precision = 12, scale = 3)
    private BigDecimal refMin;

    @Column(name = "ref_max", precision = 12, scale = 3)
    private BigDecimal refMax;

    public ResultadoItem(String prueba, String valor, String unidad, String refMin, String refMax) {
        this.prueba = prueba;
        this.valor = new BigDecimal(valor);
        this.unidad = unidad;
        this.refMin = refMin == null ? null : new BigDecimal(refMin);
        this.refMax = refMax == null ? null : new BigDecimal(refMax);
    }

    /** -1 bajo, 0 normal, 1 alto */
    public int bandera() {
        if (refMin != null && valor.compareTo(refMin) < 0) return -1;
        if (refMax != null && valor.compareTo(refMax) > 0) return 1;
        return 0;
    }
}
