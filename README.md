# Portal Web — Laboratorio Clínico Virgen de las Nieves (microservicios)

Portal web y app móvil instalable para reservar citas, pagar con Yape, Plin o transferencia, seguir la muestra paso a paso y consultar resultados validados.
Un solo ingreso (correo + contraseña) para **pacientes**, **médicos**, **personal** y **administrador**.

Esta rama (`microservicios`) divide el sistema en **6 microservicios** con la arquitectura de las guías del curso:
Config Server, Eureka, Gateway, OpenFeign, Circuit Breaker (Resilience4j) y LoadBalancer. La rama `main` conserva
la versión anterior (una sola aplicación). La guía completa está en `docs/Guia_Microservicios_Laboratorio.docx`.

| Capa | Tecnología |
|---|---|
| Frontend | React 19 + Vite + Tailwind 4 (diseño propio: azul andino / rojo clínico, fuentes locales) |
| Microservicios | Java 25 + Spring Boot 4.1.2 + Spring Cloud 2025.1.4 · OpenFeign · Resilience4j · springdoc (Swagger) |
| Bases de datos | PostgreSQL 16 (4 bases, con triggers de inmutabilidad y auditoría encadenada) y MySQL 8.4 (2 bases) |
| Configuración | Config Server leyendo GitHub: repositorio `ProyectoMS`, carpeta `clinica-config/` |
| Servidor web | Caddy 2 (HTTPS automático, cabeceras de seguridad, proxy `/api` al Gateway) |
| Correo | Gmail (contraseña de aplicación) · Mailpit en local |
| Despliegue | Docker Compose (14 contenedores) en una VM Linux de Azure |

## Gestión del proyecto (PMBOK)

El **Informe Final de Gestión del Proyecto** está en [`docs/gestion/`](docs/gestion/): Acta de Constitución (versión 2),
gestión de interesados, plan de gestión del alcance con **EDT y diccionario de la EDT**, plan del cronograma (ruta crítica y
Gantt), plan de costos (presupuesto y curva S) y diagramas **BPMN 2.0** del proceso del laboratorio.
Se regenera con `python3 docs/gestion/generar_informe.py`.

## Entregables: aplicativo y manuales

| Entregable | Dónde |
|---|---|
| Aplicativo web (funcional, en la nube) | https://labvirgen.northcentralus.cloudapp.azure.com |
| Aplicativo móvil | La misma dirección, instalable en Android, iPhone y PC (botón **Instalar app**; ver manual de instalación, cap. 4) |
| Código fuente | Este repositorio, rama `microservicios` |
| Manual de instalación | [`docs/manuales/Manual_de_Instalacion_LabVirgen.pdf`](docs/manuales/Manual_de_Instalacion_LabVirgen.pdf) (también en .docx) |
| Manual de configuración | [`docs/manuales/Manual_de_Configuracion_LabVirgen.pdf`](docs/manuales/Manual_de_Configuracion_LabVirgen.pdf) (también en .docx) |
| Manual de uso | [`docs/manuales/Manual_de_Uso_LabVirgen.pdf`](docs/manuales/Manual_de_Uso_LabVirgen.pdf) (también en .docx) |

Los manuales se regeneran con `python3 docs/manuales/generar_manuales.py` (capturas reales en `docs/manuales/capturas/`,
tomadas con `docs/manuales/herramientas/capturar.mjs` sobre una copia con datos de ejemplo).

## Estructura de carpetas

```
clinica/
├── infraestructura/          servicios del docente (Guías 1 y 2)
│   ├── ms-config-server/     :7070  configuración desde GitHub
│   ├── ms-eureka-server/     :8761  registro de servicios
│   └── ms-gateway-server/    :8080  único punto de entrada
├── microservicios/           los 6 servicios del laboratorio (cada uno con su README de lectura)
│   ├── ms-usuario-service/   :8081
│   ├── ms-analisis-service/  :8082 y :8083
│   ├── ms-cita-service/      :8084
│   ├── ms-pago-service/      :8085
│   ├── ms-resultado-service/ :8086
│   └── ms-auditoria-service/ :8087
├── frontend/                 página web (React) y Caddy
├── bd/                       scripts que crean las 6 bases
├── scripts/                  respaldo, actualización, correo y migración
├── docs/                     guía en Word, figuras y resultados de las pruebas
└── docker-compose.yml        levanta los 14 contenedores
```

Para leer el código, empieza por `microservicios/README.md`.

## Arquitectura

```
Navegador ──HTTPS──> web (Caddy :443) ──/api──> ms-gateway-server :8080 ──lb://──> microservicio
                                                        │
              ms-config-server :7070 <── GitHub         └── ms-eureka-server :8761 (registro)
```

| Servicio | Puerto | Base de datos | Qué hace |
|---|---|---|---|
| `ms-config-server` | 7070 | — | Entrega la configuración de `clinica-config/` (GitHub) a todos |
| `ms-eureka-server` | 8761 | — | Registro de servicios |
| `ms-gateway-server` | 8080 | — | Único punto de entrada, rutas `lb://` y CORS |
| `ms-usuario-service` | 8081 | PostgreSQL `ms_usuario` | Registro, ingreso (cookie JWT), cuentas, médicos y personal |
| `ms-analisis-service` | 8082 y 8083 | MySQL `ms_analisis` | Catálogo de análisis y chat; **2 instancias** (LoadBalancer) |
| `ms-cita-service` | 8084 | PostgreSQL `ms_cita` | Citas y recorrido de la muestra; llama a 4 servicios por Feign |
| `ms-pago-service` | 8085 | MySQL `ms_pago` | Pagos con Yape o en sede y comprobantes |
| `ms-resultado-service` | 8086 | PostgreSQL `ms_resultado` | Resultados, validación, PDF con QR y verificación pública |
| `ms-auditoria-service` | 8087 | PostgreSQL `ms_auditoria` | Bitácora inmutable con hash encadenado |

Entre servicios no hay claves foráneas: se guarda el id (`analisisIds`, `pacienteId`) y el dato completo se pide por
OpenFeign a un campo `@Transient`. Las rutas `/interno/**` entre servicios exigen la cabecera `X-Clave-Interna`
y el Gateway no las publica. Swagger de cada servicio: `http://localhost:<puerto>/doc/swagger-ui.html`.

## Funcionalidades (cumplimiento del Acta de Constitución)

| Requisito | Implementación |
|---|---|
| RF-01 Identidad y acceso | Ingreso por **correo + contraseña**. Los pacientes se registran y **confirman su correo**; médicos y personal los registra el administrador y reciben una **invitación** para crear su contraseña. |
| RF-01.2 Solo sus datos | Cada consulta se filtra por el dueño de la sesión; pedir un informe ajeno devuelve 404 (probado contra IDOR). |
| RF-01.3 Auditoría | Tabla de solo inserción **encadenada con SHA-256** y botón «Verificar integridad». Registra ingresos, fallos, cambios de estado, consultas de resultados, PDF y pagos. |
| RF-02 Catálogo | Público con buscador tolerante. El administrador edita precios, preparación y **parámetros con rangos de referencia**. |
| RF-03 Citas | Cupos por horario con bloqueo concurrente, sede o domicilio, aviso de ayuno, **orden médica solo si el análisis la requiere**, correo de confirmación. |
| RF-04 Trazabilidad | Orden `VN-AAMM-####` y **código de muestra** `M-AAMMDD-XXXX`. Reservada → recibida → en análisis → en validación → publicada, cada paso con fecha y usuario (tabla inmutable). |
| RF-05 Resultados | Plantilla por análisis, **doble verificación** (quien registra no valida), visible solo tras validar, **PDF con QR de verificación** y firma de quien lo emitió, comparación ▲▼ y gráfico de evolución. |
| RF-06 Médico | Solo ve los casos que el laboratorio le asigna; recibe aviso por correo (sin datos clínicos). |
| RF-07 Recuperación | Enlace de un solo uso por correo (30 min). Nadie del personal ve ni define contraseñas. |
| RF-08 Chat | Asistente de horarios, precios, preparación y pagos con el catálogo real; **no interpreta resultados**. |
| Pagos | **Yape** (número y QR configurables por el administrador): el paciente registra el n.º de operación y una captura opcional; el personal confirma. También pago en sede. |
| RNF-01 Seguridad | HTTPS, cookie de sesión HttpOnly + Secure + SameSite=Strict, CSRF, BCrypt(12), bloqueo tras 5 intentos, límite por IP, CSP estricta, HSTS, imágenes revalidadas, correos sin datos clínicos. |
| RNF-03/04 | Triggers impiden modificar resultados publicados y borrar usuarios, citas, pagos o resultados. |
| RNF-05/06 | Botón **A+** (letra grande), diseño adaptable con barra inferior en celular, PWA instalable. |

## Cuentas

- **Administrador**: se crea al primer arranque con `ADMIN_EMAIL` (+ `ADMIN_PASSWORD`, o invitación por correo si se deja vacío).
- Los datos del sistema anterior se pasan a las 6 bases con `scripts/migrar-monolito.py` (ver abajo).

## Levantar en local (con Docker)

```bash
cp .env.example .env        # cambia DB_PASSWORD, JWT_SECRET, CLAVE_INTERNA y ADMIN_EMAIL
docker compose up -d --build
# Portal:            https://localhost
# Eureka:            http://localhost:8761
# Gateway:           http://localhost:8080/api/analisis
# Correos de prueba: http://localhost:8025  (Mailpit)
docker compose logs -f ms-cita-service
docker compose down              # detener (los datos quedan en los volúmenes)
```

Orden de arranque (lo respeta `depends_on`): bases de datos → config → eureka → microservicios → gateway → web.

**Pasar los datos del sistema anterior** (una sola vez, con las bases recién creadas):
```bash
DB_PASSWORD=... python3 -I scripts/migrar-monolito.py respaldo-del-monolito.sql.gz
```

## Pruebas del curso

Los resultados reales están en `docs/pruebas/` y explicados en la guía (Parte D):

| Prueba | Cómo |
|---|---|
| Eureka | http://localhost:8761: 6 servicios + Gateway, el catálogo con 2 instancias |
| Config | `curl -u root:123456 http://localhost:7070/ms-cita-service/development` |
| CRUD | `POST/GET/PUT/DELETE http://localhost:8080/api/admin/catalogo` (sesión de administrador) |
| OpenFeign | `GET http://localhost:8080/api/paciente/citas/{id}`: trae los análisis y el pago de otros servicios |
| Circuit Breaker | `docker stop ms-analisis-service ms-analisis-service-2` y repetir el GET: 200 con fallback |
| LoadBalancer | `docker logs ms-analisis-service` y `ms-analisis-service-2`: las llamadas se alternan |

## API (resumen)

| Grupo | Rutas | Acceso |
|---|---|---|
| Autenticación | `POST /api/auth/{login,logout,registro,verificar,reenviar,olvide,crear-clave}`, `GET /api/auth/me` | público |
| Público | `GET /api/analisis`, `/api/disponibilidad`, `/api/info`, `/api/verificar/{codigo}`, `POST /api/chat` | público |
| Paciente | `/api/paciente/citas[/{id}]`, `POST /api/paciente/pagos/{citaId}`, `/evolucion`, `/resultados/{id}[/pdf]` | PACIENTE |
| Médico | `/api/medico/casos`, `/api/medico/resultados/{id}[/pdf]` | MEDICO |
| Personal | `/api/personal/{resumen,citas,bandeja,pagos,pacientes,medicos}`, `PATCH citas/{id}/{estado,medico}`, `PUT citas/{id}/resultado`, `POST citas/{id}/{validar,devolver}` | PERSONAL, ADMIN |
| Administración | `/api/admin/{usuarios,catalogo,auditoria,configuracion}` | ADMIN |
| Mi cuenta | `/api/cuenta/{datos,clave,cerrar-sesiones,actividad,mis-datos}` | con sesión |

La sesión viaja en una cookie HttpOnly; las peticiones que modifican datos envían la cabecera `X-XSRF-TOKEN`.

## Despliegue en Azure

1. **Crear la VM**: Ubuntu Server 24.04, **8 GB de RAM** (`Standard_B2as_v2`), clave SSH, puertos 80/443 abiertos
   y 22 (solo con llave SSH), IP pública con *DNS name label*.
2. **Descargar el proyecto con Git** dentro de la VM y prepararla (una vez):
   ```bash
   git clone --branch microservicios https://github.com/julioticacala53-web/laboratorio-virgen-de-las-nieves.git clinica
   cd clinica && bash scripts/instalar-vm.sh
   ```
3. **Configurar** `~/clinica/.env` en el servidor: `SITE_ADDRESS` y `APP_URL` con el DNS, `DB_PASSWORD`,
   `JWT_SECRET`, `CLAVE_INTERNA`, `ADMIN_EMAIL` y el correo (`bash scripts/configurar-correo.sh tu@gmail.com` desde tu PC).
4. `sudo docker compose up -d --build` y abrir `https://TU_DNS` (el certificado HTTPS se obtiene solo).

| Tarea | Comando |
|---|---|
| Actualizar el servidor (después de `git push`) | `bash scripts/actualizar.sh` desde tu PC, o en el servidor: `git pull && sudo docker compose up -d --build` |
| Respaldo de las 6 bases | `bash scripts/respaldo.sh` (en el servidor) → `respaldos/microservicios-*.tar.gz` |
| Cambiar la cuenta de Gmail | `bash scripts/configurar-correo.sh tu@gmail.com` (desde tu PC) |
| Ver Eureka o Swagger del servidor | `ssh -L 8761:localhost:8761 -L 8082:localhost:8082 labvirgen` y abrir http://localhost:8761 |

## Producción actual (Azure for Students)

- **Portal:** https://labvirgen.northcentralus.cloudapp.azure.com (certificado Let's Encrypt, se renueva solo)
- **VM:** `labvirgen-vm` · Ubuntu 24.04 · Standard_B2as_v2 (2 vCPU, 8 GB) · región northcentralus · grupo `clinica_grupo`
- **Acceso:** `ssh labvirgen` (llave `~/.ssh/labvirgen_deploy`, usuario `julio`, sin contraseña). El puerto 22 acepta
  cualquier red, pero solo se entra con la llave (contraseñas y root desactivados).
- **Código en el servidor:** `~/clinica` es un clon de GitHub (rama `microservicios`); se actualiza con `git pull`.
- **Puertos abiertos a internet:** 80 (redirige a HTTPS) y 443. Config, Eureka, Gateway, servicios y bases están cerrados.

Ahorrar crédito:
```bash
az vm deallocate -g clinica_grupo -n labvirgen-vm   # apagar (no cobra cómputo)
az vm start      -g clinica_grupo -n labvirgen-vm   # encender (el portal vuelve solo en ~3 min)
```

## Pendiente (siguientes iteraciones)

- Cobro automático con pasarela empresarial (Culqi / Niubiz / Izipay, requiere RUC) en lugar de confirmar Yape a mano.
- Notificaciones por SMS / WhatsApp.
- Firma digital del PDF con certificado.
- Pruebas automatizadas en el repositorio y CI con GitHub Actions.
