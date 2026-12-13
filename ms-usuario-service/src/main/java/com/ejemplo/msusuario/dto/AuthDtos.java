package com.ejemplo.msusuario.dto;

import com.ejemplo.msusuario.entity.Usuario;

import jakarta.validation.constraints.*;

import java.time.LocalDate;

public final class AuthDtos {
    private AuthDtos() {}

    public static final String NOMBRE = "^[\\p{L}' .-]{2,80}$";

    public record Login(@NotBlank @Email @Size(max = 120) String email, @NotBlank @Size(max = 200) String password) {}

    public record Registro(
            @NotBlank(message = "Escribe tus nombres") @Pattern(regexp = NOMBRE, message = "Los nombres solo pueden tener letras") String nombres,
            @NotBlank(message = "Escribe tus apellidos") @Pattern(regexp = NOMBRE, message = "Los apellidos solo pueden tener letras") String apellidos,
            @NotBlank @Pattern(regexp = "^[0-9]{8}$", message = "El DNI debe tener 8 dígitos") String dni,
            @NotNull(message = "Indica tu fecha de nacimiento") @Past(message = "La fecha de nacimiento no es válida") LocalDate fechaNacimiento,
            @NotBlank @Pattern(regexp = "^[FM]$", message = "Indica tu sexo") String sexo,
            @NotBlank @Pattern(regexp = "^9[0-9]{8}$", message = "El celular debe tener 9 dígitos y empezar con 9") String celular,
            @NotBlank(message = "Escribe tu correo") @Email(message = "El correo no es válido") @Size(max = 120) String email,
            @NotBlank String password,
            @AssertTrue(message = "Debes aceptar el tratamiento de tus datos personales") boolean aceptaTerminos) {}

    public record Email_(@NotBlank @Email @Size(max = 120) String email) {}
    public record Token(@NotBlank @Size(max = 100) String token) {}
    public record CrearClave(@NotBlank @Size(max = 100) String token, @NotBlank String password) {}
    public record Mensaje(String mensaje) {}

    public record Perfil(Long id, String email, String nombres, String apellidos, String nombre, String dni, String celular,
                         LocalDate fechaNacimiento, String sexo, String rol, String cmp, String rne, String especialidad,
                         String cargo, String colegiatura) {
        public static Perfil of(Usuario u) {
            return new Perfil(u.getId(), u.getEmail(), u.getNombres(), u.getApellidos(), u.getNombreFirma(), u.getDni(), u.getCelular(),
                    u.getFechaNacimiento(), u.getSexo(), u.getRol().name(), u.getCmp(), u.getRne(), u.getEspecialidad(),
                    u.getCargo(), u.getColegiatura());
        }
    }

    public static String normalizarEmail(String e) {
        return e == null ? null : e.trim().toLowerCase(java.util.Locale.ROOT);
    }

    /** "rOSA  maría" -> "Rosa María" */
    public static String capitalizar(String s) {
        StringBuilder sb = new StringBuilder();
        for (String w : s.trim().toLowerCase().split("\\s+")) {
            if (w.isEmpty()) continue;
            if (!sb.isEmpty()) sb.append(' ');
            sb.append(Character.toUpperCase(w.charAt(0))).append(w.substring(1));
        }
        return sb.toString();
    }
}
