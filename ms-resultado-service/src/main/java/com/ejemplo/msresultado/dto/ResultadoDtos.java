package com.ejemplo.msresultado.dto;

import com.ejemplo.msresultado.entity.ResultadoItem;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

public final class ResultadoDtos {
    private ResultadoDtos() {}

    public record ItemDto(String prueba, BigDecimal valor, String unidad, BigDecimal refMin, BigDecimal refMax, int bandera,
                          BigDecimal anterior, LocalDateTime fechaAnterior) {
        public static ItemDto of(ResultadoItem i, ResultadoItem previo) {
            return new ItemDto(i.getPrueba(), n(i.getValor()), i.getUnidad(), n(i.getRefMin()), n(i.getRefMax()), i.bandera(),
                    previo == null ? null : n(previo.getValor()),
                    previo == null ? null : previo.getResultado().getCitaFechaHora());
        }
    }

    public static BigDecimal n(BigDecimal b) { return b == null ? null : b.stripTrailingZeros(); }

    public record PuntoDto(LocalDateTime fecha, BigDecimal valor, int bandera) {}
    public record SerieDto(String prueba, String unidad, BigDecimal refMin, BigDecimal refMax, List<PuntoDto> puntos) {}

    public record InformeDto(Long citaId, String codigo, String codigoMuestra, String analisis, String paciente, String dni,
                             Integer edad, String sexo, LocalDateTime fechaToma, String medico,
                             String registradoPor, LocalDateTime registradoEn,
                             String validadoPor, String validadoCargo, LocalDateTime validadoEn, String codigoVerificacion,
                             boolean publicado, String observacion, long fueraDeRango, List<ItemDto> items) {}

    public record CasoDto(Long citaId, String codigo, String paciente, String dni, Integer edad, String analisis, String estado,
                          String etiqueta, LocalDateTime fecha, LocalDateTime validadoEn, Long fueraDeRango) {}

    public record ParametroPlantilla(String prueba, String unidad, BigDecimal refMin, BigDecimal refMax, BigDecimal valor) {}
    public record GrupoPlantilla(String analisis, List<ParametroPlantilla> parametros) {}
    public record Plantilla(Long citaId, String codigo, String codigoMuestra, String paciente, String estado, String observacion,
                            String registradoPor, List<GrupoPlantilla> grupos) {}

    public record NuevoItem(@NotBlank @Size(max = 100) String prueba,
                            @NotNull(message = "Falta un valor") @DecimalMin("-999999") @DecimalMax("999999999") BigDecimal valor,
                            @NotBlank @Size(max = 30) String unidad, BigDecimal refMin, BigDecimal refMax) {}

    public record NuevoResultado(@NotEmpty(message = "Ingresa al menos un valor") @Size(max = 80) @Valid List<NuevoItem> items,
                                 @Size(max = 500) String observacion) {}

    public record Nota(@Size(max = 300) String nota) {}

    public record Verificacion(boolean valido, String codigo, String paciente, String analisis, LocalDate fechaToma,
                               LocalDateTime validadoEn, String validadoPor) {}
}
