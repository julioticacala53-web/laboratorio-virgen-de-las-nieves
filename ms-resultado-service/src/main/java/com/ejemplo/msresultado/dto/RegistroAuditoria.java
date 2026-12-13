package com.ejemplo.msresultado.dto;

/** Lo que se envía a ms-auditoria-service para dejar constancia de una acción. */
public record RegistroAuditoria(Long usuarioId, String usuarioEmail, String accion, String detalle, String ip) {}
