package com.ejemplo.mspago.dto;

import jakarta.validation.constraints.*;

import java.math.BigDecimal;

public final class PagoDtos {
    private PagoDtos() {}

    /** Lo envía ms-cita-service al reservar. */
    public record PagoNuevo(@NotNull Long citaId, @NotNull @Pattern(regexp = "^(YAPE|SEDE)$") String metodo,
                            @NotNull @PositiveOrZero BigDecimal monto) {}

    /** Cobro en la sede al recibir la muestra (lo pide ms-cita-service). */
    public record CobroSede(Long usuarioId, String usuarioEmail, String usuarioNombre, String codigoCita) {}

    public record Revision(boolean aprobar, @Size(max = 200) String motivo) {}

    public record Yape(String numero, String titular, boolean tieneQr) {}

    public record YapeReq(@NotBlank @Pattern(regexp = "^9[0-9]{8}$", message = "El número de Yape tiene 9 dígitos y empieza con 9") String numero,
                          @NotBlank @Size(max = 80) @Pattern(regexp = "^[\\p{L}' .-]{3,80}$", message = "Escribe el nombre del titular como aparece en Yape") String titular) {}
}
