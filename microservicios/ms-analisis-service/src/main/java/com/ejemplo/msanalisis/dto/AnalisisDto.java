package com.ejemplo.msanalisis.dto;

import com.ejemplo.msanalisis.entity.Analisis;
import com.ejemplo.msanalisis.entity.Parametro;

import java.math.BigDecimal;
import java.util.List;

public record AnalisisDto(Long id, String codigo, String nombre, String categoria, BigDecimal precio, String entrega,
                          String preparacion, int ayunoHoras, boolean requiereOrden, boolean activo, List<ParametroDto> parametros) {

    public record ParametroDto(String nombre, String unidad, BigDecimal refMin, BigDecimal refMax) {
        static ParametroDto of(Parametro p) {
            return new ParametroDto(p.getNombre(), p.getUnidad(), n(p.getRefMin()), n(p.getRefMax()));
        }
    }

    static BigDecimal n(BigDecimal b) { return b == null ? null : b.stripTrailingZeros(); }

    public static AnalisisDto of(Analisis a) {
        return new AnalisisDto(a.getId(), a.getCodigo(), a.getNombre(), a.getCategoria(), a.getPrecio(), a.getEntrega(),
                a.getPreparacion(), a.getAyunoHoras(), a.isRequiereOrden(), a.isActivo(), null);
    }

    public static AnalisisDto conParametros(Analisis a) {
        return new AnalisisDto(a.getId(), a.getCodigo(), a.getNombre(), a.getCategoria(), a.getPrecio(), a.getEntrega(),
                a.getPreparacion(), a.getAyunoHoras(), a.isRequiereOrden(), a.isActivo(),
                a.getParametros().stream().map(ParametroDto::of).toList());
    }
}
