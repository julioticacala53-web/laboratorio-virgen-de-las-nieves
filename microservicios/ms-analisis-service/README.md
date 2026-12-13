# ms-analisis-service

Catálogo de análisis con sus parámetros (CRUD del administrador) y el chat de consultas. Corre en 2 instancias.

- Configuración: `src/main/resources/application.yml` (local) y `clinica-config/ms-analisis-service-development.yml` en GitHub (repositorio ProyectoMS).
- Clase principal: `src/main/java/com/ejemplo/msanalisis/MsAnalisisServiceApplication.java`

## Orden sugerido para leer

| Capa | Archivos |
|---|---|
| Entity: tablas de su base de datos | [`Analisis.java`](src/main/java/com/ejemplo/msanalisis/entity/Analisis.java), [`Parametro.java`](src/main/java/com/ejemplo/msanalisis/entity/Parametro.java) |
| DTO: forma del JSON que entra y sale (y lo que llega de otros servicios) | [`AnalisisDto.java`](src/main/java/com/ejemplo/msanalisis/dto/AnalisisDto.java), [`AnalisisReq.java`](src/main/java/com/ejemplo/msanalisis/dto/AnalisisReq.java), [`RegistroAuditoria.java`](src/main/java/com/ejemplo/msanalisis/dto/RegistroAuditoria.java) |
| Repository: consultas a la base | [`AnalisisRepository.java`](src/main/java/com/ejemplo/msanalisis/repository/AnalisisRepository.java) |
| Service: interfaz con las operaciones | [`AnalisisService.java`](src/main/java/com/ejemplo/msanalisis/service/AnalisisService.java) |
| ServiceImpl: la lógica del negocio | [`AnalisisServiceImpl.java`](src/main/java/com/ejemplo/msanalisis/service/impl/AnalisisServiceImpl.java) |
| Controller: las URL que atiende | [`AnalisisController.java`](src/main/java/com/ejemplo/msanalisis/controller/AnalisisController.java), [`CatalogoAdminController.java`](src/main/java/com/ejemplo/msanalisis/controller/CatalogoAdminController.java), [`ChatController.java`](src/main/java/com/ejemplo/msanalisis/controller/ChatController.java) |
| Feign: llamadas a otros servicios y su fallback (Circuit Breaker) | [`AuditoriaFeign.java`](src/main/java/com/ejemplo/msanalisis/feign/AuditoriaFeign.java), [`AuditoriaFeignFallback.java`](src/main/java/com/ejemplo/msanalisis/feign/AuditoriaFeignFallback.java), [`PagoFeign.java`](src/main/java/com/ejemplo/msanalisis/feign/PagoFeign.java), [`PagoFeignFallback.java`](src/main/java/com/ejemplo/msanalisis/feign/PagoFeignFallback.java) |
| Config: seguridad (cookie JWT, CSRF, roles) y Feign | [`FeignConfig.java`](src/main/java/com/ejemplo/msanalisis/config/FeignConfig.java), [`JwtCookieFilter.java`](src/main/java/com/ejemplo/msanalisis/config/JwtCookieFilter.java), [`LimiteFilter.java`](src/main/java/com/ejemplo/msanalisis/config/LimiteFilter.java), [`SecurityConfig.java`](src/main/java/com/ejemplo/msanalisis/config/SecurityConfig.java), [`SeguridadComun.java`](src/main/java/com/ejemplo/msanalisis/config/SeguridadComun.java) |
| Común: sesión del usuario, errores, correo y auditoría | [`Auditar.java`](src/main/java/com/ejemplo/msanalisis/comun/Auditar.java), [`ErroresHandler.java`](src/main/java/com/ejemplo/msanalisis/comun/ErroresHandler.java), [`Fallos.java`](src/main/java/com/ejemplo/msanalisis/comun/Fallos.java), [`SesionUsuario.java`](src/main/java/com/ejemplo/msanalisis/comun/SesionUsuario.java), [`UsuarioActual.java`](src/main/java/com/ejemplo/msanalisis/comun/UsuarioActual.java) |
