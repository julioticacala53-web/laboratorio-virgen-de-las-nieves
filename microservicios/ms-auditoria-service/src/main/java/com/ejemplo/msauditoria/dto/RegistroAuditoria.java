package com.ejemplo.msauditoria.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** Lo que envían los demás microservicios por Feign para dejar constancia de una acción. */
public record RegistroAuditoria(Long usuarioId, @Size(max = 120) String usuarioEmail, @NotBlank @Size(max = 40) String accion,
                                @Size(max = 500) String detalle, @Size(max = 45) String ip) {}
