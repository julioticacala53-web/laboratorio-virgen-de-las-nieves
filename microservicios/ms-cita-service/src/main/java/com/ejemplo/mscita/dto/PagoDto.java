package com.ejemplo.mscita.dto;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/** Pago de una cita, tal como lo entrega ms-pago-service (no es entidad). */
public record PagoDto(Long citaId, String metodo, String estado, BigDecimal monto, String operacion, String celularPagador, String bancoOrigen,
                      boolean tieneComprobante, LocalDateTime reportadoEn, String revisadoPor, LocalDateTime revisadoEn,
                      String motivoRechazo) {

    public boolean confirmado() {
        return "CONFIRMADO".equals(estado);
    }
}
