package com.ejemplo.msusuario.entity;


import jakarta.persistence.*;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Entity
@Table(name = "usuario")
@Getter @Setter @NoArgsConstructor
public class Usuario {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 120)
    private String email;

    @Column(length = 100)
    private String password;

    @Column(nullable = false, length = 80)
    private String nombres;

    @Column(nullable = false, length = 80)
    private String apellidos;

    @Column(length = 8, unique = true)
    private String dni;

    @Column(length = 9)
    private String celular;

    @Column(name = "fecha_nacimiento")
    private LocalDate fechaNacimiento;

    @Column(length = 1)
    private String sexo;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private Rol rol;

    @Column(length = 6) private String cmp;
    @Column(length = 6) private String rne;
    @Column(length = 80) private String especialidad;
    @Column(length = 80) private String cargo;
    @Column(length = 12) private String colegiatura;

    @Column(name = "email_verificado", nullable = false)
    private boolean emailVerificado;

    @Column(nullable = false)
    private boolean activo = true;

    @Column(name = "intentos_fallidos", nullable = false)
    private int intentosFallidos;

    @Column(name = "bloqueado_hasta")
    private LocalDateTime bloqueadoHasta;

    @Column(name = "version_sesion", nullable = false)
    private int versionSesion;

    @Column(name = "acepto_terminos_en")
    private LocalDateTime aceptoTerminosEn;

    @Column(name = "ultimo_acceso")
    private LocalDateTime ultimoAcceso;

    @Column(name = "creado_en", nullable = false)
    private LocalDateTime creadoEn = LocalDateTime.now();

    public String getNombreCompleto() {
        return nombres + " " + apellidos;
    }

    /** Nombre con el tratamiento profesional que aparece en informes y pantallas. */
    public String getNombreFirma() {
        return switch (rol) {
            case MEDICO -> ("F".equals(sexo) ? "Dra. " : "Dr. ") + getNombreCompleto();
            default -> getNombreCompleto();
        };
    }

    public boolean bloqueado() {
        return bloqueadoHasta != null && bloqueadoHasta.isAfter(LocalDateTime.now());
    }
}
