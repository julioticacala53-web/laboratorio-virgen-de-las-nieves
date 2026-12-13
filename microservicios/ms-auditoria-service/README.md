# ms-auditoria-service

Bitácora inmutable: cada registro guarda el hash del anterior (cadena) y se puede verificar.

- Configuración: `src/main/resources/application.yml` (local) y `clinica-config/ms-auditoria-service-development.yml` en GitHub (repositorio ProyectoMS).
- Clase principal: `src/main/java/com/ejemplo/msauditoria/MsAuditoriaServiceApplication.java`
- Reglas de la base (PostgreSQL): `src/main/resources/triggers.sql`

## Orden sugerido para leer

| Capa | Archivos |
|---|---|
| Entity: tablas de su base de datos | [`Auditoria.java`](src/main/java/com/ejemplo/msauditoria/entity/Auditoria.java) |
| DTO: forma del JSON que entra y sale (y lo que llega de otros servicios) | [`Actividad.java`](src/main/java/com/ejemplo/msauditoria/dto/Actividad.java), [`Pagina.java`](src/main/java/com/ejemplo/msauditoria/dto/Pagina.java), [`RegistroAuditoria.java`](src/main/java/com/ejemplo/msauditoria/dto/RegistroAuditoria.java) |
| Repository: consultas a la base | [`AuditoriaRepository.java`](src/main/java/com/ejemplo/msauditoria/repository/AuditoriaRepository.java) |
| Service: interfaz con las operaciones | [`AuditoriaService.java`](src/main/java/com/ejemplo/msauditoria/service/AuditoriaService.java) |
| ServiceImpl: la lógica del negocio | [`AuditoriaServiceImpl.java`](src/main/java/com/ejemplo/msauditoria/service/impl/AuditoriaServiceImpl.java) |
| Controller: las URL que atiende | [`AuditoriaController.java`](src/main/java/com/ejemplo/msauditoria/controller/AuditoriaController.java), [`AuditoriaInternoController.java`](src/main/java/com/ejemplo/msauditoria/controller/AuditoriaInternoController.java) |
| Config: seguridad (cookie JWT, CSRF, roles) y Feign | [`FeignConfig.java`](src/main/java/com/ejemplo/msauditoria/config/FeignConfig.java), [`JwtCookieFilter.java`](src/main/java/com/ejemplo/msauditoria/config/JwtCookieFilter.java), [`SecurityConfig.java`](src/main/java/com/ejemplo/msauditoria/config/SecurityConfig.java), [`SeguridadComun.java`](src/main/java/com/ejemplo/msauditoria/config/SeguridadComun.java) |
| Común: sesión del usuario, errores, correo y auditoría | [`ErroresHandler.java`](src/main/java/com/ejemplo/msauditoria/comun/ErroresHandler.java), [`Fallos.java`](src/main/java/com/ejemplo/msauditoria/comun/Fallos.java), [`SesionUsuario.java`](src/main/java/com/ejemplo/msauditoria/comun/SesionUsuario.java), [`UsuarioActual.java`](src/main/java/com/ejemplo/msauditoria/comun/UsuarioActual.java) |
