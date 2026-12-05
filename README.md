# Portal Web — Laboratorio Clínico Virgen de las Nieves

Portal para reservar citas, pagar con Yape, seguir la muestra paso a paso y consultar resultados validados.
Un solo ingreso (correo + contraseña) para **pacientes**, **médicos**, **personal** y **administrador**.

| Capa | Tecnología |
|---|---|
| Frontend | React 19 + Vite + Tailwind 4 (diseño propio: azul andino / rojo clínico, fuentes locales) |
| Backend | Java 21 + Spring Boot 3.5 (Web, Data JPA, Security, Validation, Mail, Flyway) · OpenPDF + ZXing |
| Base de datos | PostgreSQL 16 (triggers de inmutabilidad y auditoría encadenada) |
| Servidor web | Caddy 2 (HTTPS automático, cabeceras de seguridad, proxy `/api`) |
| Correo | SMTP (correo institucional) · Mailpit en local |
| Despliegue | Docker Compose en una VM Linux (Azure) |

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
- **Demostración** (`DEMO_DATA=true`), correos `@example.com` (dominio reservado):

| Rol | Correo | Contraseña |
|---|---|---|
| Paciente | rosa.quispe@example.com | Paciente2026 |
| Médico | luis.condori@example.com | Medico2026 |
| Personal (registra) | miguel.ccama@example.com | Personal2026 |
| Personal (valida) | carmen.huanca@example.com | Personal2026 |

## Levantar en local (con Docker)

```bash
cp .env.example .env        # cambia DB_PASSWORD, JWT_SECRET y ADMIN_EMAIL
docker compose up -d --build
# Portal:            http://localhost:8088
# Correos de prueba: http://localhost:8025  (Mailpit)
docker compose logs -f backend
docker compose down              # detener (los datos quedan en el volumen)
docker compose down -v           # detener y borrar la base (vuelve a cargar la demo)
```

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

## Despliegue en Azure (VM Ubuntu)

1. **Crear la VM**: Ubuntu Server 24.04, clave SSH, puertos 22/80/443, IP pública estática con *DNS name label*
   (ej. `labvirgen.eastus.cloudapp.azure.com`). Activa *Auto-shutdown* y una alerta de presupuesto.
2. **Preparar la VM**:
   ```bash
   ssh -i clave.pem azureuser@IP
   sudo apt update && sudo apt upgrade -y
   curl -fsSL https://get.docker.com | sudo sh
   sudo usermod -aG docker $USER && exit      # vuelve a entrar
   # swap de 2 GB (necesario en tamaños B1s / 1 GB RAM)
   sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
   echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
   ```
3. **Subir el proyecto** (con GitHub o con `scp -r`):
   ```bash
   git clone https://github.com/TU_USUARIO/clinica.git && cd clinica
   cp .env.example .env && nano .env
   #   DB_PASSWORD y JWT_SECRET nuevos (openssl rand -base64 48)
   #   SITE_ADDRESS=labvirgen.eastus.cloudapp.azure.com
   #   APP_URL=https://labvirgen.eastus.cloudapp.azure.com
   #   HTTP_PORT=80  DEMO_DATA=false  ADMIN_EMAIL=tu-correo-institucional
   #   MAIL_HOST / MAIL_USERNAME / MAIL_PASSWORD (ver .env.example)
   docker compose up -d --build
   ```
4. Abre `https://TU_DNS` — Caddy obtiene el certificado HTTPS automáticamente.

**Actualizar**: `git pull && docker compose up -d --build`

**Respaldo de la base**: `docker compose exec db pg_dump -U laboratorio laboratorio > respaldo.sql`

## Pendiente (siguientes iteraciones)

- Cobro automático con pasarela empresarial (Culqi / Niubiz / Izipay, requiere RUC) en lugar de confirmar Yape a mano.
- Notificaciones por SMS / WhatsApp.
- Firma digital del PDF con certificado.
- Pruebas automatizadas en el repositorio y CI con GitHub Actions.

## Producción actual (Azure for Students)

- **Portal:** https://labvirgen.northcentralus.cloudapp.azure.com (certificado Let's Encrypt, se renueva solo)
- **VM:** `labvirgen-vm` · Ubuntu 24.04 · Standard_B2als_v2 (2 vCPU, 4 GB) · región northcentralus · grupo `clinica_grupo`
- **Puertos abiertos:** 22 (SSH solo con llave), 80 (redirige a HTTPS), 443 (HTTPS). Firewall `ufw` + `fail2ban` dentro de la VM.

Ahorrar crédito (la suscripción de estudiante no permite el apagado automático):
```bash
az vm deallocate -g clinica_grupo -n labvirgen-vm   # apagar (no cobra cómputo)
az vm start      -g clinica_grupo -n labvirgen-vm   # encender (el portal vuelve solo en ~1 min)
```
Ver correos de prueba del servidor: `ssh -L 8025:localhost:8025 julio@labvirgen.northcentralus.cloudapp.azure.com` y abrir http://localhost:8025
