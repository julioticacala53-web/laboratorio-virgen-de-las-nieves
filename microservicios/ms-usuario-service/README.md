# ms-usuario-service

Registro, confirmación de correo, ingreso con cookie JWT, recuperación de contraseña, cuentas, médicos y personal.

- Configuración: `src/main/resources/application.yml` (local) y `clinica-config/ms-usuario-service-development.yml` en GitHub (repositorio ProyectoMS).
- Clase principal: `src/main/java/com/ejemplo/msusuario/MsUsuarioServiceApplication.java`
- Reglas de la base (PostgreSQL): `src/main/resources/triggers.sql`

## Orden sugerido para leer

| Capa | Archivos |
|---|---|
| Entity: tablas de su base de datos | [`Rol.java`](src/main/java/com/ejemplo/msusuario/entity/Rol.java), [`TokenCuenta.java`](src/main/java/com/ejemplo/msusuario/entity/TokenCuenta.java), [`Usuario.java`](src/main/java/com/ejemplo/msusuario/entity/Usuario.java) |
| DTO: forma del JSON que entra y sale (y lo que llega de otros servicios) | [`Actividad.java`](src/main/java/com/ejemplo/msusuario/dto/Actividad.java), [`AuthDtos.java`](src/main/java/com/ejemplo/msusuario/dto/AuthDtos.java), [`RegistroAuditoria.java`](src/main/java/com/ejemplo/msusuario/dto/RegistroAuditoria.java), [`UsuarioInterno.java`](src/main/java/com/ejemplo/msusuario/dto/UsuarioInterno.java) |
| Repository: consultas a la base | [`TokenCuentaRepository.java`](src/main/java/com/ejemplo/msusuario/repository/TokenCuentaRepository.java), [`UsuarioRepository.java`](src/main/java/com/ejemplo/msusuario/repository/UsuarioRepository.java) |
| Service: interfaz con las operaciones | [`AuthService.java`](src/main/java/com/ejemplo/msusuario/service/AuthService.java), [`PoliticaClave.java`](src/main/java/com/ejemplo/msusuario/service/PoliticaClave.java), [`SesionService.java`](src/main/java/com/ejemplo/msusuario/service/SesionService.java), [`TokenService.java`](src/main/java/com/ejemplo/msusuario/service/TokenService.java) |
| Controller: las URL que atiende | [`AuthController.java`](src/main/java/com/ejemplo/msusuario/controller/AuthController.java), [`CuentaController.java`](src/main/java/com/ejemplo/msusuario/controller/CuentaController.java), [`PersonalUsuariosController.java`](src/main/java/com/ejemplo/msusuario/controller/PersonalUsuariosController.java), [`UsuarioInternoController.java`](src/main/java/com/ejemplo/msusuario/controller/UsuarioInternoController.java), [`UsuariosAdminController.java`](src/main/java/com/ejemplo/msusuario/controller/UsuariosAdminController.java) |
| Feign: llamadas a otros servicios y su fallback (Circuit Breaker) | [`AuditoriaFeign.java`](src/main/java/com/ejemplo/msusuario/feign/AuditoriaFeign.java), [`AuditoriaFeignFallback.java`](src/main/java/com/ejemplo/msusuario/feign/AuditoriaFeignFallback.java), [`CitaFeign.java`](src/main/java/com/ejemplo/msusuario/feign/CitaFeign.java), [`CitaFeignFallback.java`](src/main/java/com/ejemplo/msusuario/feign/CitaFeignFallback.java) |
| Config: seguridad (cookie JWT, CSRF, roles) y Feign | [`AdminInicial.java`](src/main/java/com/ejemplo/msusuario/config/AdminInicial.java), [`FeignConfig.java`](src/main/java/com/ejemplo/msusuario/config/FeignConfig.java), [`InternoFilter.java`](src/main/java/com/ejemplo/msusuario/config/InternoFilter.java), [`JwtCookieFilter.java`](src/main/java/com/ejemplo/msusuario/config/JwtCookieFilter.java), [`LimiteFilter.java`](src/main/java/com/ejemplo/msusuario/config/LimiteFilter.java), [`SecurityConfig.java`](src/main/java/com/ejemplo/msusuario/config/SecurityConfig.java) |
| Común: sesión del usuario, errores, correo y auditoría | [`Auditar.java`](src/main/java/com/ejemplo/msusuario/comun/Auditar.java), [`CorreoService.java`](src/main/java/com/ejemplo/msusuario/comun/CorreoService.java), [`ErroresHandler.java`](src/main/java/com/ejemplo/msusuario/comun/ErroresHandler.java), [`Fallos.java`](src/main/java/com/ejemplo/msusuario/comun/Fallos.java), [`UsuarioActual.java`](src/main/java/com/ejemplo/msusuario/comun/UsuarioActual.java) |
