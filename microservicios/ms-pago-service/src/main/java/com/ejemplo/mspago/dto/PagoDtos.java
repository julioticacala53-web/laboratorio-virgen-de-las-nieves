package com.ejemplo.mspago.dto;

import jakarta.validation.constraints.*;

import java.math.BigDecimal;

public final class PagoDtos {
    private PagoDtos() {}

    /** Lo envía ms-cita-service al reservar. */
    public record PagoNuevo(@NotNull Long citaId, @NotNull @Pattern(regexp = "^(YAPE|PLIN|TRANSFERENCIA|SEDE)$") String metodo,
                            @NotNull @PositiveOrZero BigDecimal monto) {}

    /** Cobro en la sede al recibir la muestra (lo pide ms-cita-service). */
    public record CobroSede(Long usuarioId, String usuarioEmail, String usuarioNombre, String codigoCita) {}

    public record Revision(boolean aprobar, @Size(max = 200) String motivo) {}

    /** Billetera digital (Yape o Plin): número, titular y si tiene QR. */
    public record Billetera(String numero, String titular, boolean tieneQr) {}

    public record BilleteraReq(@NotBlank @Pattern(regexp = "^9[0-9]{8}$", message = "El número tiene 9 dígitos y empieza con 9") String numero,
                               @NotBlank @Size(max = 80) @Pattern(regexp = "^[\\p{L}' .-]{3,80}$", message = "Escribe el nombre del titular como aparece en la app") String titular) {}

    /** Cuenta bancaria para transferencias. */
    public record Transferencia(String banco, String titular, String cuenta, String cci) {}

    public record TransferenciaReq(@NotBlank @Size(max = 40) String banco,
                                   @NotBlank @Size(max = 80) @Pattern(regexp = "^[\\p{L}' .&-]{3,80}$", message = "Escribe el nombre del titular de la cuenta") String titular,
                                   @NotBlank @Pattern(regexp = "^[0-9-]{8,24}$", message = "El número de cuenta solo lleva dígitos y guiones") String cuenta,
                                   @NotBlank @Pattern(regexp = "^[0-9]{20}$", message = "El CCI tiene 20 dígitos") String cci) {}
}
