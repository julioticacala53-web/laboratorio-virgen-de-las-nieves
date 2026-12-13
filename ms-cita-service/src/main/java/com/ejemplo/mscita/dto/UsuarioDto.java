package com.ejemplo.mscita.dto;

import java.time.LocalDate;

/** Usuario (paciente o médico), tal como lo entrega ms-usuario-service (no es entidad). */
public record UsuarioDto(Long id, String email, String nombres, String apellidos, String nombre, String nombreFirma,
                         String dni, String celular, LocalDate fechaNacimiento, String sexo, String rol, String cmp,
                         String especialidad, String cargo, String colegiatura, boolean activo, boolean emailVerificado) {}
