package com.ejemplo.msresultado.comun;

/** Datos del usuario que inició sesión, leídos del JWT (no se consulta la base de usuarios). */
public record SesionUsuario(Long id, String rol, String nombre, String email) {

    public boolean es(String r) {
        return r.equals(rol);
    }

    public boolean esPersonal() {
        return "PERSONAL".equals(rol) || "ADMIN".equals(rol);
    }
}
