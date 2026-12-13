# ms-cita-service

Reserva de citas y recorrido de la muestra. Es el que más usa OpenFeign: llama al catálogo, usuarios, pagos y auditoría.

- Configuración: `src/main/resources/application.yml` (local) y `clinica-config/ms-cita-service-development.yml` en GitHub (repositorio ProyectoMS).
- Clase principal: `src/main/java/com/ejemplo/mscita/MsCitaServiceApplication.java`
- Reglas de la base (PostgreSQL): `src/main/resources/triggers.sql`

## Orden sugerido para leer

| Capa | Archivos |
|---|---|
| Entity: tablas de su base de datos | [`Cita.java`](src/main/java/com/ejemplo/mscita/entity/Cita.java), [`CitaEvento.java`](src/main/java/com/ejemplo/mscita/entity/CitaEvento.java), [`EstadoCita.java`](src/main/java/com/ejemplo/mscita/entity/EstadoCita.java), [`Modalidad.java`](src/main/java/com/ejemplo/mscita/entity/Modalidad.java) |
| DTO: forma del JSON que entra y sale (y lo que llega de otros servicios) | [`AnalisisDto.java`](src/main/java/com/ejemplo/mscita/dto/AnalisisDto.java), [`CitaDtos.java`](src/main/java/com/ejemplo/mscita/dto/CitaDtos.java), [`PagoDto.java`](src/main/java/com/ejemplo/mscita/dto/PagoDto.java), [`RegistroAuditoria.java`](src/main/java/com/ejemplo/mscita/dto/RegistroAuditoria.java), [`UsuarioDto.java`](src/main/java/com/ejemplo/mscita/dto/UsuarioDto.java) |
| Repository: consultas a la base | [`CitaRepository.java`](src/main/java/com/ejemplo/mscita/repository/CitaRepository.java) |
| Service: interfaz con las operaciones | [`CitaService.java`](src/main/java/com/ejemplo/mscita/service/CitaService.java) |
| ServiceImpl: la lógica del negocio | [`CitaServiceImpl.java`](src/main/java/com/ejemplo/mscita/service/impl/CitaServiceImpl.java) |
| Controller: las URL que atiende | [`CitaInternoController.java`](src/main/java/com/ejemplo/mscita/controller/CitaInternoController.java), [`DisponibilidadController.java`](src/main/java/com/ejemplo/mscita/controller/DisponibilidadController.java), [`PacienteCitaController.java`](src/main/java/com/ejemplo/mscita/controller/PacienteCitaController.java), [`PersonalCitaController.java`](src/main/java/com/ejemplo/mscita/controller/PersonalCitaController.java) |
| Feign: llamadas a otros servicios y su fallback (Circuit Breaker) | [`AnalisisFeign.java`](src/main/java/com/ejemplo/mscita/feign/AnalisisFeign.java), [`AnalisisFeignFallback.java`](src/main/java/com/ejemplo/mscita/feign/AnalisisFeignFallback.java), [`AuditoriaFeign.java`](src/main/java/com/ejemplo/mscita/feign/AuditoriaFeign.java), [`AuditoriaFeignFallback.java`](src/main/java/com/ejemplo/mscita/feign/AuditoriaFeignFallback.java), [`PagoFeign.java`](src/main/java/com/ejemplo/mscita/feign/PagoFeign.java), [`PagoFeignFallback.java`](src/main/java/com/ejemplo/mscita/feign/PagoFeignFallback.java), [`UsuarioFeign.java`](src/main/java/com/ejemplo/mscita/feign/UsuarioFeign.java), [`UsuarioFeignFallback.java`](src/main/java/com/ejemplo/mscita/feign/UsuarioFeignFallback.java) |
| Config: seguridad (cookie JWT, CSRF, roles) y Feign | [`FeignConfig.java`](src/main/java/com/ejemplo/mscita/config/FeignConfig.java), [`JwtCookieFilter.java`](src/main/java/com/ejemplo/mscita/config/JwtCookieFilter.java), [`SecurityConfig.java`](src/main/java/com/ejemplo/mscita/config/SecurityConfig.java), [`SeguridadComun.java`](src/main/java/com/ejemplo/mscita/config/SeguridadComun.java) |
| Común: sesión del usuario, errores, correo y auditoría | [`Auditar.java`](src/main/java/com/ejemplo/mscita/comun/Auditar.java), [`CorreoService.java`](src/main/java/com/ejemplo/mscita/comun/CorreoService.java), [`ErroresHandler.java`](src/main/java/com/ejemplo/mscita/comun/ErroresHandler.java), [`Fallos.java`](src/main/java/com/ejemplo/mscita/comun/Fallos.java), [`SesionUsuario.java`](src/main/java/com/ejemplo/mscita/comun/SesionUsuario.java), [`UsuarioActual.java`](src/main/java/com/ejemplo/mscita/comun/UsuarioActual.java) |
