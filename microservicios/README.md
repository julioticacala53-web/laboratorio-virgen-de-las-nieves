# Microservicios del laboratorio

Los 6 servicios de negocio. Todos siguen los paquetes del docente: `entity`, `dto`, `repository`, `service` e `impl`, `controller` y `feign`. Para entender el sistema, lee en este orden:

1. **ms-analisis-service**: el más simple; un CRUD con su controller y service.
2. **ms-cita-service**: muestra OpenFeign, fallback y Circuit Breaker (`feign/` y `service/impl/CitaServiceImpl.java`).
3. **ms-usuario-service**: el ingreso y la cookie de sesión que usan todos.
4. **ms-pago-service**, **ms-resultado-service** y **ms-auditoria-service**.

| Servicio | Qué hace |
|---|---|
| [`ms-analisis-service`](ms-analisis-service/README.md) | Catálogo de análisis con sus parámetros (CRUD del administrador) y el chat de consultas. Corre en 2 instancias. |
| [`ms-auditoria-service`](ms-auditoria-service/README.md) | Bitácora inmutable: cada registro guarda el hash del anterior (cadena) y se puede verificar. |
| [`ms-cita-service`](ms-cita-service/README.md) | Reserva de citas y recorrido de la muestra. Es el que más usa OpenFeign: llama al catálogo, usuarios, pagos y auditoría. |
| [`ms-pago-service`](ms-pago-service/README.md) | Pagos con Yape (número de operación y captura) o en la sede, y la configuración de Yape del laboratorio. |
| [`ms-resultado-service`](ms-resultado-service/README.md) | Registro y validación de resultados, informe PDF con QR y verificación pública del informe. |
| [`ms-usuario-service`](ms-usuario-service/README.md) | Registro, confirmación de correo, ingreso con cookie JWT, recuperación de contraseña, cuentas, médicos y personal. |
