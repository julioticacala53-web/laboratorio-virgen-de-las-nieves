package com.ejemplo.mspago.dto;

import com.ejemplo.mspago.entity.Pago;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/** Pago tal como lo ve el navegador y ms-cita-service. */
public record PagoDto(Long citaId, String metodo, String estado, BigDecimal monto, String operacion, String celularPagador, String bancoOrigen,
                      boolean tieneComprobante, LocalDateTime reportadoEn, String revisadoPor, LocalDateTime revisadoEn,
                      String motivoRechazo) {
    public static PagoDto of(Pago p) {
        return p == null ? null : new PagoDto(p.getCitaId(), p.getMetodo().name(), p.getEstado().name(), p.getMonto(), p.getOperacion(),
                p.getCelularPagador(), p.getBancoOrigen(), p.getComprobanteTipo() != null, p.getReportadoEn(), p.getRevisadoPor(), p.getRevisadoEn(),
                p.getMotivoRechazo());
    }
}
