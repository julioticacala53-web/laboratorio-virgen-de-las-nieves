package com.ejemplo.msusuario.dto;

import com.ejemplo.msusuario.entity.Usuario;

import java.time.LocalDate;

/** Datos de un usuario que necesitan los otros microservicios (cita, resultado) por OpenFeign. */
public record UsuarioInterno(Long id, String email, String nombres, String apellidos, String nombre, String nombreFirma,
                             String dni, String celular, LocalDate fechaNacimiento, String sexo, String rol, String cmp,
                             String especialidad, String cargo, String colegiatura, boolean activo, boolean emailVerificado) {
    public static UsuarioInterno of(Usuario u) {
        return new UsuarioInterno(u.getId(), u.getEmail(), u.getNombres(), u.getApellidos(), u.getNombreCompleto(), u.getNombreFirma(),
                u.getDni(), u.getCelular(), u.getFechaNacimiento(), u.getSexo(), u.getRol().name(), u.getCmp(),
                u.getEspecialidad(), u.getCargo(), u.getColegiatura(), u.isActivo(), u.isEmailVerificado());
    }
}
