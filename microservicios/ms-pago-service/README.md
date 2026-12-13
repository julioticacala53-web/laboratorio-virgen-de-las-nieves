# ms-pago-service

Pagos con Yape (número de operación y captura) o en la sede, y la configuración de Yape del laboratorio.

- Configuración: `src/main/resources/application.yml` (local) y `clinica-config/ms-pago-service-development.yml` en GitHub (repositorio ProyectoMS).
- Clase principal: `src/main/java/com/ejemplo/mspago/MsPagoServiceApplication.java`

## Orden sugerido para leer

| Capa | Archivos |
|---|---|
| Entity: tablas de su base de datos | [`Comprobante.java`](src/main/java/com/ejemplo/mspago/entity/Comprobante.java), [`Configuracion.java`](src/main/java/com/ejemplo/mspago/entity/Configuracion.java), [`Pago.java`](src/main/java/com/ejemplo/mspago/entity/Pago.java) |
| DTO: forma del JSON que entra y sale (y lo que llega de otros servicios) | [`PagoDto.java`](src/main/java/com/ejemplo/mspago/dto/PagoDto.java), [`PagoDtos.java`](src/main/java/com/ejemplo/mspago/dto/PagoDtos.java), [`RegistroAuditoria.java`](src/main/java/com/ejemplo/mspago/dto/RegistroAuditoria.java) |
| Repository: consultas a la base | [`ComprobanteRepository.java`](src/main/java/com/ejemplo/mspago/repository/ComprobanteRepository.java), [`ConfiguracionRepository.java`](src/main/java/com/ejemplo/mspago/repository/ConfiguracionRepository.java), [`PagoRepository.java`](src/main/java/com/ejemplo/mspago/repository/PagoRepository.java) |
| Service: interfaz con las operaciones | [`ConfiguracionService.java`](src/main/java/com/ejemplo/mspago/service/ConfiguracionService.java), [`PagoService.java`](src/main/java/com/ejemplo/mspago/service/PagoService.java) |
| ServiceImpl: la lógica del negocio | [`ConfiguracionServiceImpl.java`](src/main/java/com/ejemplo/mspago/service/impl/ConfiguracionServiceImpl.java), [`PagoServiceImpl.java`](src/main/java/com/ejemplo/mspago/service/impl/PagoServiceImpl.java) |
| Controller: las URL que atiende | [`ConfiguracionController.java`](src/main/java/com/ejemplo/mspago/controller/ConfiguracionController.java), [`InfoController.java`](src/main/java/com/ejemplo/mspago/controller/InfoController.java), [`PacientePagoController.java`](src/main/java/com/ejemplo/mspago/controller/PacientePagoController.java), [`PagoInternoController.java`](src/main/java/com/ejemplo/mspago/controller/PagoInternoController.java), [`PersonalPagoController.java`](src/main/java/com/ejemplo/mspago/controller/PersonalPagoController.java) |
| Feign: llamadas a otros servicios y su fallback (Circuit Breaker) | [`AuditoriaFeign.java`](src/main/java/com/ejemplo/mspago/feign/AuditoriaFeign.java), [`AuditoriaFeignFallback.java`](src/main/java/com/ejemplo/mspago/feign/AuditoriaFeignFallback.java), [`CitaFeign.java`](src/main/java/com/ejemplo/mspago/feign/CitaFeign.java), [`CitaFeignFallback.java`](src/main/java/com/ejemplo/mspago/feign/CitaFeignFallback.java) |
| Config: seguridad (cookie JWT, CSRF, roles) y Feign | [`FeignConfig.java`](src/main/java/com/ejemplo/mspago/config/FeignConfig.java), [`JwtCookieFilter.java`](src/main/java/com/ejemplo/mspago/config/JwtCookieFilter.java), [`LimiteFilter.java`](src/main/java/com/ejemplo/mspago/config/LimiteFilter.java), [`SecurityConfig.java`](src/main/java/com/ejemplo/mspago/config/SecurityConfig.java), [`SeguridadComun.java`](src/main/java/com/ejemplo/mspago/config/SeguridadComun.java) |
| Común: sesión del usuario, errores, correo y auditoría | [`Auditar.java`](src/main/java/com/ejemplo/mspago/comun/Auditar.java), [`CorreoService.java`](src/main/java/com/ejemplo/mspago/comun/CorreoService.java), [`Descargas.java`](src/main/java/com/ejemplo/mspago/comun/Descargas.java), [`ErroresHandler.java`](src/main/java/com/ejemplo/mspago/comun/ErroresHandler.java), [`Fallos.java`](src/main/java/com/ejemplo/mspago/comun/Fallos.java), [`Imagenes.java`](src/main/java/com/ejemplo/mspago/comun/Imagenes.java), [`SesionUsuario.java`](src/main/java/com/ejemplo/mspago/comun/SesionUsuario.java), [`UsuarioActual.java`](src/main/java/com/ejemplo/mspago/comun/UsuarioActual.java) |
