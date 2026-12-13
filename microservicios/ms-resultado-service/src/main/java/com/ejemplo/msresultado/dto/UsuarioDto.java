package com.ejemplo.msresultado.dto;

/** Datos de quien valida (cargo y colegiatura van en el informe). Lo entrega ms-usuario-service. */
public record UsuarioDto(Long id, String rol, String nombreFirma, String cargo, String colegiatura) {}
