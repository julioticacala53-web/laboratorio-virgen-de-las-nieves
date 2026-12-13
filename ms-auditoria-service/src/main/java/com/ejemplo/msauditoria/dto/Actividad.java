package com.ejemplo.msauditoria.dto;

import java.time.LocalDateTime;

/** Actividad reciente de una cuenta («Mi cuenta» → actividad). */
public record Actividad(String accion, String detalle, String ip, LocalDateTime fecha) {}
