package com.ejemplo.mscita.entity;


/** Recorrido de la muestra (RF-04): reservada → recibida → en análisis → en validación → publicada. */
public enum EstadoCita {
    PENDIENTE("Reservada"), RECIBIDA("Muestra recibida"), EN_ANALISIS("En análisis"),
    EN_VALIDACION("En validación"), PUBLICADA("Resultado publicado"), CANCELADA("Cancelada");

    public final String etiqueta;
    EstadoCita(String e) { this.etiqueta = e; }
}
