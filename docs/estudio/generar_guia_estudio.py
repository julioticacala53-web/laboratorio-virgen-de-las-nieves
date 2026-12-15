#!/usr/bin/env python3
"""Guía de estudio para la exposición: cómo está estructurado el software LabVirgen (Word y PDF).

Uso:  python3 docs/estudio/generar_guia_estudio.py
Antes genera los diagramas de tablas con los tipos reales de las bases (figuras_er.py).
"""
import subprocess
import sys
import tempfile
from pathlib import Path

E = Path(__file__).resolve().parent
sys.path.insert(0, str(E.parent / "gestion"))

import figuras_er as ER          # noqa: E402
import generar_informe as GI     # noqa: E402

gm = GI.gm
F = E / "figuras"
FA = E.parent / "figuras"        # figuras de arquitectura de la guía de microservicios


class Guia(GI.Informe):
    def guardar(self, construir):
        destino = E / f"{self.archivo}.docx"
        for pasada in (1, 2):
            self.reiniciar()
            construir(self)
            self._escribir_indice()
            self.doc.save(destino)
            pdf = self._pdf(destino)
            if pasada == 1:
                self._leer_paginas(pdf)
        print(f"{destino.name}: {self.nfig} figuras, {self.ntab} tablas, {self._num_paginas(pdf)} páginas")

    def _pdf(self, docx):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to",
                            "pdf", "--outdir", str(E), str(docx)], check=True, capture_output=True, timeout=300)
        return E / f"{self.archivo}.pdf"

    def h1(self, texto, salto=True):
        if salto and (self.n1 > 0 or self.presentacion):
            self.doc.add_paragraph().add_run().add_break(gm.WD_BREAK.PAGE)
        self.n1 += 1; self.n2 = 0; self.n3 = 0
        t = f"{self.n1}. {texto.upper()}"
        self.doc.add_heading(t, level=1); self.toc.append((1, t))

    def reiniciar(self):
        super().reiniciar()
        self.presentacion = False

    def sin_numero(self, texto):
        self.presentacion = True
        self.doc.add_heading(texto.upper(), level=1); self.toc.append((1, texto.upper()))

    def salto(self):
        self.doc.add_paragraph().add_run().add_break(gm.WD_BREAK.PAGE)

    def pregunta(self, q, r):
        p = self.doc.add_paragraph(); x = p.add_run("P: " + q.replace("`", "")); x.bold = True
        p.paragraph_format.space_after = gm.Pt(1); p.paragraph_format.keep_with_next = True
        p = self._runs(self.doc.add_paragraph(), "R: " + r)
        p.alignment = gm.WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = gm.Pt(7)


# columnas explicadas en lenguaje sencillo (solo las que conviene saber de memoria)
COLUMNAS = {
    "usuario": [
        ("id", "Número único de cada persona (lo pone la base solo)."),
        ("email", "Correo con el que entra. No se puede repetir (UNIQUE)."),
        ("password", "Contraseña cifrada con BCrypt; nunca se guarda la contraseña real."),
        ("dni", "DNI de 8 dígitos. Tampoco se puede repetir."),
        ("rol", "PACIENTE, MEDICO, PERSONAL o ADMIN: decide qué pantallas ve."),
        ("cmp, rne, especialidad", "Datos solo para médicos (colegiatura y especialidad)."),
        ("cargo, colegiatura", "Datos solo para el personal del laboratorio."),
        ("email_verificado", "Pasa a verdadero cuando el paciente confirma su correo."),
        ("activo", "Si el administrador desactiva la cuenta, queda en falso y ya no puede entrar."),
        ("intentos_fallidos, bloqueado_hasta", "Bloqueo temporal si se equivocan muchas veces de contraseña."),
        ("version_sesion", "Sube en 1 al «cerrar todas las sesiones»: los tokens viejos dejan de valer."),
    ],
    "token_cuenta": [
        ("usuario_id", "FK: a qué usuario pertenece el enlace enviado por correo."),
        ("tipo", "VERIFICAR (24 h), RESTABLECER contraseña (30 min) o INVITACION de personal (72 h)."),
        ("hash", "Huella del token. Si alguien roba la base, no puede usar los enlaces."),
        ("expira_en, usado_en", "Hasta cuándo vale y cuándo se usó (cada enlace sirve una vez)."),
    ],
    "analisis": [
        ("codigo", "Código corto del análisis, único (ej.: HEM-01)."),
        ("nombre, categoria", "Nombre que ve el paciente y su grupo (Hematología, Bioquímica…)."),
        ("precio", "Precio en soles, DECIMAL(10,2) para no perder céntimos."),
        ("entrega, preparacion, ayuno_horas", "Cuándo está el resultado y cómo debe venir el paciente."),
        ("requiere_orden", "Si necesita orden médica."),
        ("activo", "Si el administrador lo oculta del catálogo sin borrarlo."),
    ],
    "analisis_parametro": [
        ("analisis_id", "FK: a qué análisis pertenece."),
        ("nombre, unidad", "Qué se mide y en qué unidad (Hemoglobina, g/dL)."),
        ("ref_min, ref_max", "Rango normal. Sirve para marcar si un valor está alto o bajo."),
    ],
    "cita": [
        ("codigo", "Código de la reserva que ve el paciente (único)."),
        ("codigo_muestra", "Código del tubo o frasco cuando se recibe la muestra."),
        ("paciente_id", "Id del paciente en ms_usuario (no es FK, es otra base)."),
        ("paciente_nombres … paciente_sexo", "Copia de los datos del paciente al momento de reservar."),
        ("medico_id, medico_nombre…", "Médico asignado (opcional), también copiado de ms_usuario."),
        ("fecha_hora, modalidad, direccion", "Cuándo y dónde: en SEDE o a DOMICILIO (con dirección)."),
        ("estado", "En qué paso va la muestra (ver capítulo 6)."),
        ("total", "Suma de los precios de los análisis elegidos."),
    ],
    "cita_evento": [
        ("cita_id", "FK: a qué cita pertenece el evento."),
        ("estado, nota", "A qué estado pasó la cita y un comentario."),
        ("usuario_id, usuario_nombre", "Quién hizo el cambio (id de ms_usuario y su nombre)."),
        ("fecha", "Cuándo pasó. Con esto se arma la línea de tiempo de la muestra."),
    ],
    "cita_analisis": [
        ("cita_id", "FK a la cita."),
        ("analisis_id", "Id del análisis en ms_analisis. Una fila por cada análisis reservado."),
    ],
    "pago": [
        ("cita_id", "Id de la cita (único: un pago por cita)."),
        ("metodo", "YAPE, PLIN, TRANSFERENCIA o SEDE."),
        ("estado", "PENDIENTE → POR_CONFIRMAR (el paciente reportó) → CONFIRMADO o RECHAZADO."),
        ("operacion", "Número de operación del Yape/Plin/banco. Único: evita usar el mismo voucher dos veces."),
        ("revisado_por, revisado_en, motivo_rechazo", "Quién del personal revisó el pago y por qué lo rechazó."),
    ],
    "comprobante": [
        ("pago_id", "Clave primaria que es igual al id del pago (relación 1 a 1)."),
        ("imagen", "La foto del voucher (LONGBLOB). Va aparte para que la tabla pago sea liviana."),
    ],
    "configuracion": [
        ("clave", "Nombre del dato (ej.: número de Yape, titular, banco)."),
        ("texto, binario", "El valor en texto o una imagen (el QR de Yape o Plin)."),
    ],
    "resultado": [
        ("cita_id", "Id de la cita (único: un resultado por cita)."),
        ("paciente_id", "Id del paciente, para listar sus resultados rápido (tiene índice)."),
        ("registrado_por_id", "Quién escribió los valores (técnico)."),
        ("validado_por_id", "Quién los revisó y aprobó. Debe ser otra persona."),
        ("codigo_verificacion", "Código del QR: cualquiera puede comprobar que el PDF es auténtico."),
        ("observacion", "Comentario del profesional."),
    ],
    "resultado_item": [
        ("resultado_id", "FK al resultado."),
        ("prueba, valor, unidad", "Cada parámetro medido y su valor (Hemoglobina = 13.5 g/dL)."),
        ("ref_min, ref_max", "Rango normal copiado del catálogo al momento del examen."),
    ],
    "auditoria": [
        ("fecha, accion, detalle", "Qué pasó y cuándo (INGRESO, CAMBIO_ESTADO, PAGO_CONFIRMADO…)."),
        ("usuario_id, usuario_email", "Quién lo hizo."),
        ("ip", "Desde qué dirección se conectó."),
        ("hash_anterior, hash", "Cadena SHA-256: cada fila «sella» a la anterior; si alguien cambia una, se nota."),
    ],
}

BASES = [  # base, figura, título, explicación, tablas
    ("ms_usuario", "er_ms_usuario.png", "ms_usuario: cuentas y sesiones",
     "Es la base del servicio **ms-usuario-service** (PostgreSQL). Guarda a **todas las personas** del sistema "
     "en una sola tabla: pacientes, médicos, personal y administradores; lo que cambia es la columna `rol`. "
     "La tabla `token_cuenta` guarda los enlaces que se mandan por correo (confirmar el correo, recuperar "
     "contraseña, invitación al personal).",
     ["usuario", "token_cuenta"]),
    ("ms_analisis", "er_ms_analisis.png", "ms_analisis: el catálogo",
     "Es la base de **ms-analisis-service** (MySQL). Es el catálogo que ve el público: cada análisis con su "
     "precio y su preparación, y sus **parámetros** (lo que se mide) con el rango normal. Este servicio corre en "
     "**2 instancias** (puertos 8082 y 8083) que comparten la misma base: así se demuestra el LoadBalancer.",
     ["analisis", "analisis_parametro"]),
    ("ms_cita", "er_ms_cita.png", "ms_cita: reservas y recorrido de la muestra",
     "Es la base de **ms-cita-service** (PostgreSQL), el corazón del sistema. `cita` es la reserva; "
     "`cita_analisis` dice qué análisis se pidieron (una fila por análisis) y `cita_evento` es el historial de "
     "cambios de estado. Fíjate en las líneas moradas: `paciente_id`, `medico_id` y `analisis_id` apuntan a "
     "**otras bases**, por eso no son FK.",
     ["cita", "cita_analisis", "cita_evento"]),
    ("ms_pago", "er_ms_pago.png", "ms_pago: pagos y comprobantes",
     "Es la base de **ms-pago-service** (MySQL). Cada cita tiene un pago. Si el paciente paga con Yape, Plin o "
     "transferencia, sube la foto del voucher (tabla `comprobante`) y el personal lo confirma o rechaza. "
     "`configuracion` guarda los datos de cobro del laboratorio (número y QR de Yape/Plin, cuenta bancaria).",
     ["pago", "comprobante", "configuracion"]),
    ("ms_resultado", "er_ms_resultado.png", "ms_resultado: resultados y validación",
     "Es la base de **ms-resultado-service** (PostgreSQL). `resultado` es el informe de una cita y "
     "`resultado_item` cada valor medido. La regla más importante del negocio vive aquí: **quien registra no "
     "puede validar** (`registrado_por_id` debe ser distinto de `validado_por_id`). Al publicar se genera el PDF "
     "con un QR que lleva el `codigo_verificacion`.",
     ["resultado", "resultado_item"]),
    ("ms_auditoria", "er_ms_auditoria.png", "ms_auditoria: la bitácora",
     "Es la base de **ms-auditoria-service** (PostgreSQL). Una sola tabla donde se anota **todo lo importante** "
     "que pasa en el sistema. Es de solo inserción: dos triggers de la base impiden `UPDATE` y `DELETE`, y cada "
     "fila guarda el hash de la anterior, como una cadena. El administrador tiene un botón «Verificar "
     "integridad» que recalcula la cadena.",
     ["auditoria"]),
]


def construir(m):
    m.portada()
    m.indice_lugar()

    # ------------------------------------------------------------------ presentación
    m.sin_numero("Presentación")
    m.p("Esta guía es para **estudiar antes de la exposición**. Explica, con dibujos y palabras simples, cómo está "
        "armado por dentro el sistema **LabVirgen** del Laboratorio Clínico Virgen de las Nieves: sus piezas "
        "(microservicios), sus **bases de datos con todas sus tablas** y cómo se comunican entre sí.")
    m.p("Los diagramas de tablas no son inventados: los tipos de cada columna se sacaron de las bases de datos "
        "reales del sistema (PostgreSQL y MySQL) y las relaciones salen del código fuente.")
    m.nota("La idea en 30 segundos",
           "LabVirgen no es un solo programa grande, sino **6 programas pequeños** (microservicios), cada uno con su "
           "propia base de datos: usuarios, catálogo de análisis, citas, pagos, resultados y auditoría. Delante de "
           "ellos hay **3 servidores de apoyo**: el Gateway (la única puerta de entrada), Eureka (la guía telefónica "
           "que sabe dónde está cada servicio) y el Config Server (que reparte la configuración). Cuando un servicio "
           "necesita un dato de otro, no lee su base: **se lo pide por HTTP con OpenFeign**.")
    m.tabla("Cómo estudiar esta guía", ["Si tienes…", "Lee…"], [
        ("10 minutos", "La idea en 30 segundos, el capítulo 1 y la hoja de repaso (capítulo 10)."),
        ("30 minutos", "Además, el capítulo 3 (mapa de las 13 tablas) y el capítulo 6 (recorrido de la muestra)."),
        ("1 hora o más", "Todo, y practica las preguntas del capítulo 8 en voz alta con tu grupo."),
    ], [4, 13])

    # ------------------------------------------------------------------ 1. arquitectura
    m.h1("El sistema en una sola imagen")
    m.h2("Qué hace LabVirgen")
    m.vinetas([
        "El **paciente** se registra, ve el catálogo, **reserva** análisis (en la sede o a domicilio), **paga** "
        "con Yape, Plin, transferencia o en la sede, y **descarga su resultado en PDF** con un código QR.",
        "El **personal** recibe la muestra, confirma pagos, registra los valores y **valida** resultados de otros.",
        "El **médico** ve los resultados de los pacientes que tiene asignados.",
        "El **administrador** maneja usuarios, catálogo, datos de pago y revisa la **auditoría**.",
    ])
    m.h2("La arquitectura")
    m.fig(FA / "fig01-arquitectura.png", "Arquitectura de microservicios de LabVirgen", alto_max=11)
    m.p("Léela de arriba hacia abajo: el navegador entra por **Caddy** (HTTPS), que pasa todo lo que empieza con "
        "`/api` al **Gateway**. El Gateway pregunta a **Eureka** dónde está el servicio que corresponde y le "
        "reenvía la petición. Abajo están los **6 microservicios**, cada uno con **su propia base de datos**.")
    m.tabla("Las piezas del sistema y una comparación para recordarlas", ["Pieza", "Puerto", "Qué hace",
                                                                          "Es como…"], [
        ("web (Caddy + React)", "443", "Muestra las pantallas y da el candado HTTPS", "La fachada del local"),
        ("ms-gateway-server", "8080", "Única puerta de entrada; reparte cada ruta /api al servicio correcto",
         "La recepción"),
        ("ms-eureka-server", "8761", "Registro: cada servicio se anota y dice dónde está", "La guía telefónica"),
        ("ms-config-server", "7070", "Reparte la configuración (yml) guardada en GitHub", "El tablero de avisos"),
        ("ms-usuario-service", "8081", "Registro, ingreso, cuentas, médicos y personal", "Admisión"),
        ("ms-analisis-service", "8082 y 8083", "Catálogo de análisis y chat (2 instancias)", "La carta de precios"),
        ("ms-cita-service", "8084", "Reservas y estados de la muestra", "La agenda"),
        ("ms-pago-service", "8085", "Pagos y comprobantes", "La caja"),
        ("ms-resultado-service", "8086", "Resultados, validación, PDF con QR", "El área de informes"),
        ("ms-auditoria-service", "8087", "Bitácora a prueba de cambios", "La cámara de seguridad"),
    ], [4.3, 2.2, 7, 3.5], tam=9.5)
    m.h2("Cómo viaja una petición")
    m.fig(FA / "fig02-recorrido-get.png", "Recorrido de una petición: ver el catálogo", alto_max=10)
    m.numerada([
        "El navegador pide `GET /api/analisis` al Gateway.",
        "El Gateway pregunta a Eureka dónde está `ms-analisis-service`; Eureka responde con sus 2 instancias.",
        "El Gateway elige una (por turnos, *round robin*) y le pasa la petición.",
        "El servicio consulta su base MySQL `ms_analisis` y devuelve la lista en JSON.",
    ])

    # ------------------------------------------------------------------ 2. cómo leer
    m.h1("Cómo leer un diagrama de base de datos")
    m.p("Los diagramas de esta guía usan el mismo estilo que **MySQL Workbench**. Cada caja es una **tabla**: arriba "
        "el nombre (franja azul) y debajo sus **columnas** con su tipo de dato.")
    m.fig(F / "er_leyenda.png", "Leyenda de los diagramas de tablas", alto_max=4)
    m.tabla("Los símbolos, explicados", ["Símbolo", "Nombre", "Qué significa"], [
        ("Llave dorada", "Clave primaria (PK)", "Identifica a cada fila; no se repite. Casi siempre es `id`."),
        ("Rombo rojo", "Clave foránea (FK)", "Columna que apunta a la PK de otra tabla **de la misma base**. "
         "La base no deja guardar un valor que no exista."),
        ("Rombo morado", "Id de otro microservicio", "Guarda el id de una tabla que está en **otra base**. No "
         "puede ser FK; el dato completo se pide por OpenFeign."),
        ("Rombo celeste lleno", "NOT NULL", "Campo obligatorio."),
        ("Rombo vacío", "NULL", "Campo opcional, puede quedar en blanco."),
        ("Dos rayitas  ||", "Uno y solo uno", "En ese lado de la línea hay exactamente una fila."),
        ("Pata de gallo  >|", "Muchos", "En ese lado puede haber una o varias filas."),
    ], [3.3, 3.7, 10])
    m.p("**Ejemplo para leer en voz alta:** entre `usuario` y `token_cuenta` hay dos rayitas del lado de usuario y "
        "una pata de gallo del lado de token_cuenta. Se lee: «**un usuario tiene muchos tokens, y cada token es de "
        "un solo usuario**». Eso es una relación **uno a muchos (1 : N)**, y se hace con la FK "
        "`token_cuenta.usuario_id → usuario.id`.")
    m.tabla("Los tipos de dato que aparecen", ["Tipo", "Para qué se usa", "Ejemplo"], [
        ("BIGINT", "Números enteros grandes: todos los id", "15"),
        ("VARCHAR(n)", "Texto de hasta n letras", "email VARCHAR(120)"),
        ("DECIMAL(10,2)", "Dinero o medidas exactas (10 dígitos, 2 decimales)", "45.50"),
        ("BOOLEAN / BIT(1)", "Sí o no (PostgreSQL usa BOOLEAN, MySQL usa BIT)", "activo = true"),
        ("DATE / TIMESTAMP / DATETIME", "Fecha, o fecha con hora", "2026-12-15 08:30"),
        ("ENUM(…)", "Una lista cerrada de valores (MySQL)", "metodo = 'YAPE'"),
        ("LONGBLOB", "Archivos binarios grandes, como imágenes", "foto del voucher"),
    ], [4.2, 8.3, 4.5])

    # ------------------------------------------------------------------ 3. mapa general
    m.h1("El modelo de datos completo")
    m.p("El sistema tiene **6 bases de datos** (4 en PostgreSQL y 2 en MySQL) con **13 tablas** en total. En el "
        "mapa de la página siguiente están todas, agrupadas por base. Para que se lea, cada tabla muestra solo sus "
        "columnas principales; el detalle completo de cada una está en el capítulo 4.")
    m.tabla("Resumen de las 6 bases", ["Base", "Motor", "Microservicio", "Tablas", "Qué guarda"], [
        ("ms_usuario", "PostgreSQL", "ms-usuario-service", "usuario, token_cuenta", "Personas y enlaces de correo"),
        ("ms_analisis", "MySQL", "ms-analisis-service", "analisis, analisis_parametro", "Catálogo y rangos"),
        ("ms_cita", "PostgreSQL", "ms-cita-service", "cita, cita_analisis, cita_evento", "Reservas e historial"),
        ("ms_pago", "MySQL", "ms-pago-service", "pago, comprobante, configuracion", "Cobros y vouchers"),
        ("ms_resultado", "PostgreSQL", "ms-resultado-service", "resultado, resultado_item", "Informes y valores"),
        ("ms_auditoria", "PostgreSQL", "ms-auditoria-service", "auditoria", "Bitácora encadenada"),
    ], [2.6, 2.3, 3.6, 4.6, 3.9], tam=9.5)
    m.fig_horizontal(F / "er_mapa_general.png", "Mapa de las 6 bases de datos y sus 13 tablas")
    m.h2("¿Por qué cada servicio tiene su propia base?")
    m.p("Es el patrón **«una base de datos por servicio»** (*database per service*). Cada microservicio es **dueño** "
        "de sus datos: nadie más entra a su base. Así:")
    m.vinetas([
        "Si se cae la base de pagos, el catálogo y el registro **siguen funcionando**.",
        "Cada servicio puede usar el motor que mejor le quede (por eso hay PostgreSQL y MySQL).",
        "Se puede cambiar una tabla de un servicio **sin romper** a los demás.",
    ])
    m.h2("Entonces, ¿cómo se relacionan datos de bases distintas?")
    m.p("Con las **líneas moradas** del mapa. Por ejemplo, `cita.paciente_id` guarda el número del paciente, pero "
        "**no puede ser FK** porque la tabla `usuario` está en otra base (otro servidor lógico). Para mostrar el "
        "nombre del paciente hay dos técnicas, y el sistema usa las dos:")
    m.numerada_simple([
        "**Preguntar por OpenFeign:** `ms-cita-service` llama a `ms-usuario-service` (`GET /interno/usuarios/{id}`) y "
        "recibe los datos. En la entidad `Cita` esos datos van en un campo `@Transient` (no se guarda).",
        "**Copiar el dato al guardar:** al reservar, la cita copia nombre, DNI y correo del paciente "
        "(`paciente_nombres`, `paciente_dni`…). Es una «foto» del momento: el informe sale igual aunque después "
        "el paciente cambie su celular, y la cita se puede mostrar aunque `ms-usuario` esté caído.",
    ])
    m.tabla("Todas las referencias entre bases (líneas moradas)", ["Columna", "Apunta a", "Tipo"], [
        ("cita.paciente_id", "ms_usuario → usuario.id", "muchas citas → 1 paciente"),
        ("cita.medico_id", "ms_usuario → usuario.id", "muchas citas → 1 médico (opcional)"),
        ("cita_evento.usuario_id", "ms_usuario → usuario.id", "quién cambió el estado"),
        ("cita_analisis.analisis_id", "ms_analisis → analisis.id", "análisis reservados"),
        ("pago.cita_id", "ms_cita → cita.id", "1 pago por cita (UNIQUE)"),
        ("resultado.cita_id", "ms_cita → cita.id", "1 resultado por cita (UNIQUE)"),
        ("resultado.paciente_id", "ms_usuario → usuario.id", "dueño del resultado"),
        ("resultado.registrado_por_id / validado_por_id", "ms_usuario → usuario.id", "quién registró y quién validó"),
        ("auditoria.usuario_id", "ms_usuario → usuario.id", "quién hizo la acción"),
    ], [6.4, 5.3, 5.3], tam=9.5)

    # ------------------------------------------------------------------ 4. detalle
    m.h1("Cada base de datos en detalle")
    m.p("Aquí está cada base con **todas sus columnas reales**. Debajo de cada diagrama hay una tabla con las "
        "columnas que conviene saber explicar.")
    for i, (bd, fig, tit, texto, tablas) in enumerate(BASES):
        if i:
            m.salto()
        m.h2(tit)
        m.p(texto)
        m.fig(F / fig, f"Tablas de la base {bd}", alto_max=13.5 if bd in ("ms_usuario", "ms_cita") else 11)
        filas = [(t, f"**{c}**", d) for t in tablas for c, d in COLUMNAS[t]]
        m.tabla(f"Columnas importantes de {bd}", ["Tabla", "Columna", "Qué guarda"], filas, [3.4, 4.8, 8.8],
                tam=9.5)

    # ------------------------------------------------------------------ 5. comunicación
    m.h1("Cómo se comunican los microservicios")
    m.p("Cuando un servicio necesita datos de otro, usa **OpenFeign**: se escribe una *interfaz* de Java con las "
        "rutas del otro servicio y Spring hace la llamada HTTP sola. No se pone la dirección IP: se usa el "
        "**nombre** del servicio (por ejemplo `ms-usuario-service`) y Eureka dice dónde está.")
    m.fig(F / "feign_quien_llama.png", "Quién llama a quién con OpenFeign", alto_max=11.5)
    m.codigo('''@FeignClient(name = "ms-analisis-service", path = "/api/analisis",
             fallback = AnalisisFeignFallback.class)
public interface AnalisisFeign {
    @GetMapping("/lote")
    List<AnalisisDto> buscarVarios(@RequestParam("ids") List<Long> ids);
}''')
    m.p("Ese es el cliente real que usa `ms-cita-service` para pedir los nombres y precios de los análisis de una "
        "cita. `fallback` es el **plan B**: la clase que responde si el catálogo no contesta.")
    m.h2("Circuit Breaker y LoadBalancer")
    m.fig(FA / "fig05-feign-cb-lb.png", "OpenFeign con Circuit Breaker y LoadBalancer", alto_max=10.5)
    m.tabla("Los tres mecanismos que protegen las llamadas", ["Mecanismo", "Qué hace", "Comparación"], [
        ("Circuit Breaker (Resilience4j)", "Mira las últimas 10 llamadas; si fallan 50 % o más (con al menos 5), "
         "«se abre» y durante 10 s ya no llama: responde el fallback al instante. Luego prueba con 3 llamadas.",
         "La llave térmica de la casa"),
        ("Fallback", "Respuesta de emergencia: lista vacía o «servicio no disponible», sin que la página se caiga.",
         "El plan B"),
        ("Time limiter", "Si la respuesta tarda más de 3 s, se corta y se usa el fallback.",
         "No esperar en la cola para siempre"),
        ("LoadBalancer", "Reparte las llamadas entre las 2 instancias de ms-analisis-service (8082 y 8083).",
         "Un banco con dos cajeros"),
    ], [4, 9, 4], tam=9.5)

    # ------------------------------------------------------------------ 6. recorrido
    m.h1("El recorrido de una muestra")
    m.p("Esta es la parte que más se pregunta, porque une todas las tablas. La columna `cita.estado` dice en qué "
        "paso va la muestra:")
    m.fig(F / "recorrido_estados.png", "Estados de la cita y lo que se guarda en cada paso", alto_max=8)
    m.tabla("Paso a paso, con las tablas que cambian", ["Paso", "Quién", "Servicio", "Tablas que cambian"], [
        ("1. Reservar", "Paciente", "ms-cita → ms-analisis, ms-usuario, ms-pago",
         "INSERT en cita y cita_analisis; ms-pago crea pago PENDIENTE"),
        ("2. Pagar", "Paciente", "ms-pago", "pago pasa a POR_CONFIRMAR; INSERT en comprobante"),
        ("3. Confirmar pago", "Personal", "ms-pago", "pago CONFIRMADO o RECHAZADO (revisado_por)"),
        ("4. Recibir muestra", "Personal", "ms-cita", "cita RECIBIDA, codigo_muestra; INSERT en cita_evento"),
        ("5. Registrar valores", "Técnico", "ms-resultado → ms-analisis, ms-cita",
         "INSERT en resultado y resultado_item; cita EN_VALIDACION"),
        ("6. Validar", "Otro profesional", "ms-resultado", "validado_por_id, codigo_verificacion; cita PUBLICADA"),
        ("7. Descargar PDF", "Paciente", "ms-resultado", "Solo lectura; se anota en auditoria"),
        ("8. Verificar QR", "Cualquiera", "ms-resultado", "Busca por codigo_verificacion (página pública)"),
    ], [3, 2.6, 5, 6.4], tam=9.5)
    m.nota("En todos los pasos",
           "Cada acción importante manda una fila a **auditoria** (por OpenFeign a ms-auditoria-service), y cada "
           "petición comprueba con **ms-usuario** que la sesión siga activa.")

    # ------------------------------------------------------------------ 7. código
    m.h1("Cómo está organizado el código")
    m.h2("Las carpetas del proyecto")
    m.codigo('''clinica/
├── infraestructura/
│   ├── ms-config-server/     configuración centralizada (:7070)
│   ├── ms-eureka-server/     registro de servicios (:8761)
│   └── ms-gateway-server/    puerta de entrada (:8080)
├── microservicios/
│   ├── ms-usuario-service/   ├── ms-pago-service/
│   ├── ms-analisis-service/  ├── ms-resultado-service/
│   ├── ms-cita-service/      └── ms-auditoria-service/
├── frontend/                 pantallas en React
├── bd/                       scripts de las bases
└── docker-compose.yml        levanta los 14 contenedores''')
    m.h2("Las capas dentro de un microservicio")
    m.p("Todos los microservicios tienen las **mismas capas**, en el orden que enseñó el docente. Una petición "
        "entra por el **Controller**, la lógica está en el **Service** y los datos se guardan con el **Repository**:")
    m.fig(FA / "fig03-capas-post.png", "Capas que recorre la petición «reservar una cita»", alto_max=10)
    m.tabla("Las capas, con las clases reales de ms-cita-service", ["Capa (paquete)", "Clase real", "Qué hace",
                                                                     "Es como…"], [
        ("entity", "Cita, CitaEvento, EstadoCita", "Una clase = una tabla (@Entity, @Table)", "El molde"),
        ("dto", "CitaDtos, AnalisisDto, PagoDto", "Lo que viaja en JSON; no expone la entidad completa",
         "La bandeja"),
        ("repository", "CitaRepository", "Habla con la base (JpaRepository: save, findById…)", "El almacenero"),
        ("service", "CitaService", "Interfaz: qué operaciones existen", "El menú"),
        ("service.impl", "CitaServiceImpl", "La lógica: reglas, validaciones, llamadas Feign", "El cocinero"),
        ("controller", "PacienteCitaController, PersonalCitaController", "Recibe la petición HTTP y responde",
         "El mozo"),
        ("feign", "UsuarioFeign, AnalisisFeign, PagoFeign (+ Fallback)", "Clientes para llamar a otros servicios",
         "El teléfono"),
        ("config", "SecurityConfig, JwtCookieFilter, FeignConfig", "Seguridad y ajustes", "Las reglas de la casa"),
    ], [2.8, 5.2, 5.6, 3.4], tam=9.5)
    m.h2("Seguridad, en pocas palabras")
    m.vinetas([
        "Al ingresar, ms-usuario entrega un **JWT** (un «pase» firmado que dura 8 horas) dentro de una **cookie "
        "HttpOnly**: el JavaScript de la página no la puede leer, así se evita el robo por XSS.",
        "Cada servicio valida ese JWT por su cuenta y revisa el **rol** antes de dejar pasar.",
        "Las rutas internas entre servicios (`/interno/**`) exigen una **clave interna** y el Gateway no las publica.",
        "Desde internet solo están abiertos los puertos **80 y 443**; Eureka, Config, el Gateway y las bases no se "
        "ven desde afuera.",
    ])

    # ------------------------------------------------------------------ 8. preguntas
    m.h1("Preguntas probables en la exposición")
    Q = [
        ("¿Qué es un microservicio?",
         "Un programa pequeño que hace **una sola parte del negocio**, con su propia base de datos, y que se puede "
         "desplegar y escalar por separado. LabVirgen tiene 6."),
        ("¿Por qué no hicieron un solo sistema (monolito)?",
         "Porque si falla una parte, se cae todo. Con microservicios, si se cae pagos, el paciente igual puede ver "
         "el catálogo y sus resultados. Además, se puede poner más copias solo de lo que más se usa (el catálogo "
         "tiene 2 instancias)."),
        ("¿Cuántas tablas tiene el sistema y por qué?",
         "13 tablas en 6 bases. Cada base guarda solo lo de su servicio: 2 de usuarios, 2 del catálogo, 3 de citas, "
         "3 de pagos, 2 de resultados y 1 de auditoría."),
        ("¿Por qué `cita.paciente_id` no es clave foránea?",
         "Porque `usuario` está en otra base (ms_usuario). Una FK solo funciona dentro de la misma base. Se guarda "
         "el id y el dato completo se pide por OpenFeign; además, se copian los datos básicos del paciente a la cita."),
        ("¿Por qué usan PostgreSQL y MySQL a la vez?",
         "Para mostrar que cada servicio elige su motor (independencia tecnológica). PostgreSQL va en lo que necesita "
         "más integridad (usuarios, citas, resultados, auditoría con triggers) y MySQL en catálogo y pagos."),
        ("¿Qué pasa si se cae un microservicio?",
         "El **Circuit Breaker** lo detecta y responde con el **fallback** (plan B). La página sigue funcionando "
         "con un aviso, en vez de quedarse colgada."),
        ("¿Qué hace Eureka?",
         "Es el registro: cada servicio, al arrancar, se anota con su nombre y dirección. El Gateway y OpenFeign le "
         "preguntan a Eureka dónde está un servicio, así no se escriben IP fijas."),
        ("¿Qué hace el Gateway?",
         "Es la única puerta de entrada. Recibe todo lo que empieza con `/api` y, según la ruta, lo manda al "
         "servicio correcto (por ejemplo `/api/paciente/citas/**` va a ms-cita-service). Además aplica CORS."),
        ("¿Y el Config Server?",
         "Guarda la configuración de todos los servicios en un repositorio de GitHub (`clinica-config`). Al "
         "arrancar, cada servicio pide su archivo `.yml`. Cambiar un ajuste no obliga a recompilar."),
        ("¿Cómo evitan que alguien altere un resultado?",
         "Tres cosas: quien registra no puede validar (dos personas distintas), el PDF tiene un QR con un código que "
         "se verifica en la web, y todo queda en la auditoría encadenada con SHA-256, que no se puede editar ni "
         "borrar (triggers)."),
        ("¿Qué es la relación 1 a 1 entre pago y comprobante?",
         "`comprobante.pago_id` es a la vez su clave primaria y el id del pago. Cada pago tiene como máximo una "
         "foto. Se separó para que la tabla `pago` no cargue imágenes pesadas en cada consulta."),
        ("¿Cómo se guarda la contraseña?",
         "Cifrada con **BCrypt** (un hash con sal). Ni el administrador puede verla. Los enlaces de correo también "
         "se guardan como hash en `token_cuenta`."),
        ("¿Dónde está desplegado?",
         "En una máquina virtual de **Azure** con Docker Compose: 14 contenedores (6 servicios + 1 segunda instancia "
         "del catálogo + 3 de infraestructura + 2 bases + web + correo). El código está en GitHub."),
        ("¿Qué es un DTO y por qué no devuelven la entidad?",
         "Es el objeto que viaja en JSON. Se usa para no mostrar campos internos (por ejemplo, la contraseña) y "
         "para juntar datos que vienen de otros servicios."),
        ("¿Qué guarda `cita_evento` y para qué sirve?",
         "Cada cambio de estado de la cita, con quién lo hizo y cuándo. Con eso el paciente ve la línea de tiempo "
         "de su muestra («Recibida 08:30, En análisis 10:15…»)."),
    ]
    for q, r in Q:
        m.pregunta(q, r)

    # ------------------------------------------------------------------ 9. glosario
    m.h1("Glosario rápido")
    m.tabla("Palabras que vas a usar en la exposición", ["Palabra", "Significado simple"], [
        ("Microservicio", "Programa pequeño con una sola responsabilidad y su propia base."),
        ("API REST", "Forma de pedir datos por HTTP: GET (leer), POST (crear), PUT/PATCH (cambiar), DELETE."),
        ("JSON", "Formato de texto con el que viajan los datos: {\"nombre\": \"Hemograma\"}."),
        ("Clave primaria (PK)", "Columna que identifica a cada fila sin repetirse."),
        ("Clave foránea (FK)", "Columna que apunta a la PK de otra tabla de la misma base."),
        ("Relación 1 : N", "Una fila de un lado se relaciona con muchas del otro."),
        ("UNIQUE", "Restricción: ese valor no se puede repetir en la tabla."),
        ("Índice", "Atajo para buscar rápido por una columna (como el índice de un libro)."),
        ("Trigger", "Regla que la base ejecuta sola (aquí: impedir borrar la auditoría)."),
        ("JPA / Hibernate", "Lo que convierte clases Java (@Entity) en tablas y filas."),
        ("OpenFeign", "Cliente HTTP declarativo para que un servicio llame a otro."),
        ("Eureka", "Registro donde cada servicio se anota y se busca por nombre."),
        ("Gateway", "Puerta de entrada única que enruta las peticiones."),
        ("Circuit Breaker", "Corta las llamadas a un servicio que está fallando y usa el plan B."),
        ("LoadBalancer", "Reparte las llamadas entre varias copias de un servicio."),
        ("JWT", "Pase firmado que demuestra que iniciaste sesión."),
        ("Docker / contenedor", "Caja que trae el programa con todo lo que necesita para correr igual en cualquier PC."),
        ("Hash SHA-256", "Huella digital de un texto: si cambia una letra, cambia toda la huella."),
    ], [4.2, 12.8], tam=9.5)

    # ------------------------------------------------------------------ 10. repaso
    m.h1("Hoja de repaso (para el último vistazo)")
    m.tabla("Los números que hay que saber", ["Dato", "Valor"], [
        ("Microservicios de negocio", "6 (usuario, analisis, cita, pago, resultado, auditoria)"),
        ("Servidores de infraestructura", "3 (config :7070, eureka :8761, gateway :8080)"),
        ("Bases de datos", "6 — 4 PostgreSQL (usuario, cita, resultado, auditoria) y 2 MySQL (analisis, pago)"),
        ("Tablas", "13"),
        ("Claves foráneas reales", "5 (token→usuario, parámetro→análisis, evento→cita, cita_analisis→cita, "
         "item→resultado)"),
        ("Referencias entre bases", "9 columnas que guardan ids de otro servicio"),
        ("Contenedores en Docker", "14"),
        ("Instancias del catálogo", "2 (8082 y 8083) para el LoadBalancer"),
        ("Estados de la cita", "PENDIENTE → RECIBIDA → EN_ANALISIS → EN_VALIDACION → PUBLICADA (o CANCELADA)"),
        ("Métodos de pago", "Yape, Plin, transferencia y en la sede"),
        ("Circuit Breaker", "ventana 10 llamadas, 50 % de fallos, 10 s abierto, 3 s de límite"),
    ], [5.5, 11.5], tam=10)
    m.nota("Si te quedas en blanco, di esto",
           "«LabVirgen está dividido en 6 microservicios, cada uno con su propia base de datos. Entran por un "
           "Gateway, se encuentran entre sí con Eureka, toman su configuración del Config Server y se piden datos "
           "con OpenFeign, protegidos con Circuit Breaker. Dentro de cada base hay claves foráneas reales; entre "
           "bases solo se guarda el id, porque cada servicio es dueño de sus datos.»")


def main():
    ER.mapa_general(); ER.leyenda_png()
    ER.er_usuario(); ER.er_analisis(); ER.er_cita(); ER.er_pago(); ER.er_resultado(); ER.er_auditoria()
    ER.figura_feign(); ER.figura_estados()
    Guia("Guía de estudio: estructura del software",
         "Arquitectura, bases de datos, tablas y comunicación entre microservicios.",
         "Guia_Estudio_Estructura_LabVirgen").guardar(construir)


if __name__ == "__main__":
    main()
