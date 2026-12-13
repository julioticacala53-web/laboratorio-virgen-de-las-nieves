package com.ejemplo.msresultado.dto;

/** Cambio de estado que se pide a ms-cita-service (EN_VALIDACION, PUBLICADA o EN_ANALISIS). */
public record EventoCita(String estado, Long usuarioId, String usuarioNombre, String nota) {}
