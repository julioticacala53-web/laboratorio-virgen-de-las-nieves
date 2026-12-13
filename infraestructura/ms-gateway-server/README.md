# ms-gateway-server

Único punto de entrada (:8080). Envía cada ruta /api/... al servicio que corresponde con lb:// y aplica CORS.

- Configuración: `src/main/resources/application.yml` (local) y `clinica-config/ms-gateway-server-development.yml` en GitHub (repositorio ProyectoMS).
- Clase principal: `src/main/java/com/ejemplo/msgatewayserver/MsGatewayServerApplication.java`

## Orden sugerido para leer

| Capa | Archivos |
|---|---|
