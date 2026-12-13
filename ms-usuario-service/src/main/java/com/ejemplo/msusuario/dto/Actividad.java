package com.ejemplo.msusuario.dto;

import java.time.LocalDateTime;

/** Actividad reciente de la cuenta (la entrega ms-auditoria-service). */
public record Actividad(String accion, String detalle, String ip, LocalDateTime fecha) {}
