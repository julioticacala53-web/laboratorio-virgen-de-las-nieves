package com.ejemplo.msanalisis.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;

import java.math.BigDecimal;
import java.util.List;

/** Datos para crear o editar un análisis del catálogo (los envía el administrador). */
public record AnalisisReq(
        @NotBlank @Pattern(regexp = "^[A-Z0-9]{2,10}$", message = "Código: 2 a 10 letras mayúsculas o números") String codigo,
        @NotBlank @Size(max = 120) String nombre,
        @NotBlank @Size(max = 60) String categoria,
        @NotNull @DecimalMin("0.00") @DecimalMax("9999.99") BigDecimal precio,
        @NotBlank @Size(max = 40) String entrega,
        @NotBlank @Size(max = 160) String preparacion,
        @Min(0) @Max(14) int ayunoHoras,
        boolean requiereOrden,
        boolean activo,
        @NotEmpty(message = "Agrega al menos un parámetro") @Valid List<ParametroReq> parametros) {

    public record ParametroReq(@NotBlank @Size(max = 100) String nombre, @NotBlank @Size(max = 30) String unidad,
                               BigDecimal refMin, BigDecimal refMax) {}
}
