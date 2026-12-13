# ms-resultado-service

Registro y validación de resultados, informe PDF con QR y verificación pública del informe.

- Configuración: `src/main/resources/application.yml` (local) y `clinica-config/ms-resultado-service-development.yml` en GitHub (repositorio ProyectoMS).
- Clase principal: `src/main/java/com/ejemplo/msresultado/MsResultadoServiceApplication.java`
- Reglas de la base (PostgreSQL): `src/main/resources/triggers.sql`

## Orden sugerido para leer

| Capa | Archivos |
|---|---|
| Entity: tablas de su base de datos | [`Resultado.java`](src/main/java/com/ejemplo/msresultado/entity/Resultado.java), [`ResultadoItem.java`](src/main/java/com/ejemplo/msresultado/entity/ResultadoItem.java) |
| DTO: forma del JSON que entra y sale (y lo que llega de otros servicios) | [`AnalisisDto.java`](src/main/java/com/ejemplo/msresultado/dto/AnalisisDto.java), [`CitaDto.java`](src/main/java/com/ejemplo/msresultado/dto/CitaDto.java), [`EventoCita.java`](src/main/java/com/ejemplo/msresultado/dto/EventoCita.java), [`RegistroAuditoria.java`](src/main/java/com/ejemplo/msresultado/dto/RegistroAuditoria.java), [`ResultadoDtos.java`](src/main/java/com/ejemplo/msresultado/dto/ResultadoDtos.java), [`UsuarioDto.java`](src/main/java/com/ejemplo/msresultado/dto/UsuarioDto.java) |
| Repository: consultas a la base | [`ResultadoRepository.java`](src/main/java/com/ejemplo/msresultado/repository/ResultadoRepository.java) |
| Service: interfaz con las operaciones | [`PdfService.java`](src/main/java/com/ejemplo/msresultado/service/PdfService.java), [`ResultadoService.java`](src/main/java/com/ejemplo/msresultado/service/ResultadoService.java) |
| ServiceImpl: la lógica del negocio | [`ResultadoServiceImpl.java`](src/main/java/com/ejemplo/msresultado/service/impl/ResultadoServiceImpl.java) |
| Controller: las URL que atiende | [`MedicoController.java`](src/main/java/com/ejemplo/msresultado/controller/MedicoController.java), [`PacienteResultadoController.java`](src/main/java/com/ejemplo/msresultado/controller/PacienteResultadoController.java), [`PersonalResultadoController.java`](src/main/java/com/ejemplo/msresultado/controller/PersonalResultadoController.java), [`VerificarController.java`](src/main/java/com/ejemplo/msresultado/controller/VerificarController.java) |
| Feign: llamadas a otros servicios y su fallback (Circuit Breaker) | [`AnalisisFeign.java`](src/main/java/com/ejemplo/msresultado/feign/AnalisisFeign.java), [`AnalisisFeignFallback.java`](src/main/java/com/ejemplo/msresultado/feign/AnalisisFeignFallback.java), [`AuditoriaFeign.java`](src/main/java/com/ejemplo/msresultado/feign/AuditoriaFeign.java), [`AuditoriaFeignFallback.java`](src/main/java/com/ejemplo/msresultado/feign/AuditoriaFeignFallback.java), [`CitaFeign.java`](src/main/java/com/ejemplo/msresultado/feign/CitaFeign.java), [`CitaFeignFallback.java`](src/main/java/com/ejemplo/msresultado/feign/CitaFeignFallback.java), [`UsuarioFeign.java`](src/main/java/com/ejemplo/msresultado/feign/UsuarioFeign.java), [`UsuarioFeignFallback.java`](src/main/java/com/ejemplo/msresultado/feign/UsuarioFeignFallback.java) |
| Config: seguridad (cookie JWT, CSRF, roles) y Feign | [`FeignConfig.java`](src/main/java/com/ejemplo/msresultado/config/FeignConfig.java), [`JwtCookieFilter.java`](src/main/java/com/ejemplo/msresultado/config/JwtCookieFilter.java), [`SecurityConfig.java`](src/main/java/com/ejemplo/msresultado/config/SecurityConfig.java), [`SeguridadComun.java`](src/main/java/com/ejemplo/msresultado/config/SeguridadComun.java) |
| Común: sesión del usuario, errores, correo y auditoría | [`Auditar.java`](src/main/java/com/ejemplo/msresultado/comun/Auditar.java), [`CorreoService.java`](src/main/java/com/ejemplo/msresultado/comun/CorreoService.java), [`Descargas.java`](src/main/java/com/ejemplo/msresultado/comun/Descargas.java), [`ErroresHandler.java`](src/main/java/com/ejemplo/msresultado/comun/ErroresHandler.java), [`Fallos.java`](src/main/java/com/ejemplo/msresultado/comun/Fallos.java), [`SesionUsuario.java`](src/main/java/com/ejemplo/msresultado/comun/SesionUsuario.java), [`UsuarioActual.java`](src/main/java/com/ejemplo/msresultado/comun/UsuarioActual.java) |
