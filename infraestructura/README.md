# Infraestructura (servicios del docente)

Los 3 servicios de las Guías 1 y 2. Tienen poco código: casi todo es configuración en GitHub (`ProyectoMS/clinica-config/`).

| Servicio | Qué hace |
|---|---|
| [`ms-config-server`](ms-config-server/README.md) | Lee los yml de GitHub (repositorio ProyectoMS, carpeta clinica-config) y los entrega a cada servicio. |
| [`ms-eureka-server`](ms-eureka-server/README.md) | Registro de servicios: cada microservicio se anota aquí con su nombre, IP y puerto. |
| [`ms-gateway-server`](ms-gateway-server/README.md) | Único punto de entrada (:8080). Envía cada ruta /api/... al servicio que corresponde con lb:// y aplica CORS. |
