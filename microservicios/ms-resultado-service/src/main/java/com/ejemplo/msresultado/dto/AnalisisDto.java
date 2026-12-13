package com.ejemplo.msresultado.dto;

import java.math.BigDecimal;
import java.util.List;

/** Análisis del catálogo (ms-analisis-service) con sus parámetros, para armar la plantilla. */
public record AnalisisDto(Long id, String nombre, BigDecimal precio, List<ParametroDto> parametros) {

    public record ParametroDto(String nombre, String unidad, BigDecimal refMin, BigDecimal refMax) {}
}
