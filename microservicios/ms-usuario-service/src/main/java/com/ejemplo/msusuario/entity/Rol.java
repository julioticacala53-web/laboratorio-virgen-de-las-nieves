package com.ejemplo.msusuario.entity;


/** PERSONAL = técnico/administrativo del laboratorio. ADMIN = dirección (además gestiona usuarios, catálogo y auditoría). */
public enum Rol { PACIENTE, MEDICO, PERSONAL, ADMIN;
    public boolean esPersonal() { return this == PERSONAL || this == ADMIN; }
}
