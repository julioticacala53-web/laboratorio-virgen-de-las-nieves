package com.ejemplo.mscita.dto;

import java.math.BigDecimal;
import java.util.List;

/** Análisis del catálogo, tal como lo entrega ms-analisis-service (no es entidad). */
public record AnalisisDto(Long id, String codigo, String nombre, String categoria, BigDecimal precio, String entrega,
                          String preparacion, int ayunoHoras, boolean requiereOrden, boolean activo, List<ParametroDto> parametros) {

    public record ParametroDto(String nombre, String unidad, BigDecimal refMin, BigDecimal refMax) {}

    /** Valor que devuelve el fallback cuando el catálogo no responde. */
    public static AnalisisDto noDisponible(Long id) {
        return new AnalisisDto(id, null, "Servicio no disponible", null, null, null, null, 0, false, false, List.of());
    }

    public boolean disponible() {
        return precio != null;
    }

    /** Versión sin parámetros, como la mostraba el monolito en la lista de citas. */
    public AnalisisDto sinParametros() {
        return new AnalisisDto(id, codigo, nombre, categoria, precio, entrega, preparacion, ayunoHoras, requiereOrden, activo, null);
    }
}
