#!/usr/bin/env python3
"""Genera el Informe Final de Gestión del Proyecto LabVirgen (Word y PDF), con el formato de los manuales.

Uso:  python3 docs/gestion/generar_informe.py
Requiere: python-docx, matplotlib, LibreOffice (soffice) y poppler (pdftotext). Las figuras se generan antes.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document

G = Path(__file__).resolve().parent
RAIZ = G.parent.parent
sys.path.insert(0, str(G))
sys.path.insert(0, str(G.parent / "manuales"))

import datos_gestion as D          # noqa: E402
import figuras_gestion             # noqa: E402
import generar_manuales as gm      # noqa: E402

FIG = G / "figuras"
CAP = G.parent / "manuales" / "capturas"
ARQ = G.parent / "figuras"
PROD = FIG / "producto"


class Informe(gm.Manual):
    """Mismo formato que los manuales (portada UNAJ, índice, tablas y figuras numeradas), guardado en docs/gestion."""

    def guardar(self, construir):
        destino = G / f"{self.archivo}.docx"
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
            subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "pdf",
                            "--outdir", str(G), str(docx)], check=True, capture_output=True, timeout=300)
        return G / f"{self.archivo}.pdf"

    def fig(self, archivo, titulo, ancho=16.5, alto_max=22):
        self.figura([archivo], titulo, ancho=ancho, alto_max=alto_max)

    def _seccion(self, horizontal):
        from docx.enum.section import WD_ORIENT, WD_SECTION
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        sec.orientation = WD_ORIENT.LANDSCAPE if horizontal else WD_ORIENT.PORTRAIT
        sec.page_width, sec.page_height = (gm.Cm(29.7), gm.Cm(21)) if horizontal else (gm.Cm(21), gm.Cm(29.7))
        for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(sec, lado, gm.Cm(1.6 if horizontal else 2))
        sec.different_first_page_header_footer = False

    def fig_horizontal(self, archivo, titulo, texto=None, encabezado=None):
        """Figura grande en una hoja horizontal (A4 apaisado) y vuelta a la hoja vertical."""
        self._seccion(True)
        if encabezado:
            self.h2(encabezado)
        if texto:
            self.p(texto)
        self.figura([archivo], titulo, ancho=26.2, alto_max=15.2 if texto else 16.3)
        self._seccion(False)

    def numerada_simple(self, items):
        for i, t in enumerate(items, 1):
            q = self._runs(self.doc.add_paragraph(), f"{i}. {t}")
            q.alignment = gm.WD_ALIGN_PARAGRAPH.JUSTIFY
            q.paragraph_format.left_indent = gm.Cm(0.6); q.paragraph_format.first_line_indent = gm.Cm(-0.6)

    def _escribir_indice(self):
        ancla = self._indice_p
        t = self.doc.add_paragraph(); t.alignment = gm.WD_ALIGN_PARAGRAPH.CENTER
        r = t.add_run("ÍNDICE"); r.bold = True; r.font.size = gm.Pt(14); ancla._p.addprevious(t._p)
        for nivel, texto in self.toc:
            if nivel > 2:
                continue
            q = self.doc.add_paragraph()
            q.paragraph_format.tab_stops.add_tab_stop(gm.Cm(17), gm.WD_TAB_ALIGNMENT.RIGHT, gm.WD_TAB_LEADER.DOTS)
            q.paragraph_format.left_indent = gm.Cm(0 if nivel == 1 else 0.8)
            q.paragraph_format.space_after = gm.Pt(0)
            q.paragraph_format.space_before = gm.Pt(4 if nivel == 1 else 0)
            q.paragraph_format.line_spacing = 1.0
            r = q.add_run(texto); r.bold = nivel == 1; r.font.size = gm.Pt(10.5 if nivel == 1 else 10)
            r = q.add_run(f"\t{self.paginas.get(texto, '')}"); r.font.size = gm.Pt(10)
            ancla._p.addprevious(q._p)

    def ficha(self, filas, anchos=(4.2, 12.8), tam=10):
        """Tabla de dos columnas (campo / valor) sin título, para el diccionario de la EDT."""
        t = self.doc.add_table(rows=len(filas), cols=2)
        gm._ancho_total(t); gm._borde(t); gm._margenes_celda(t)
        for i, (k, v) in enumerate(filas):
            gm._no_partir(t.rows[i])
            a, b = t.rows[i].cells
            gm._sombra(a, "F0F0F0")
            q = a.paragraphs[0]; q.paragraph_format.space_after = gm.Pt(0)
            r = q.add_run(k); r.bold = True; r.font.size = gm.Pt(tam)
            lineas = v if isinstance(v, list) else [v]
            for j, linea in enumerate(lineas):
                q = b.paragraphs[0] if j == 0 else b.add_paragraph()
                q.paragraph_format.space_after = gm.Pt(0); q.paragraph_format.line_spacing = 1.1
                self._runs(q, ("• " + linea) if isinstance(v, list) else linea, tam)
        gm._anchos(t, list(anchos))
        self.doc.add_paragraph().paragraph_format.space_after = gm.Pt(4)


# ====================================================================== datos del informe
EQUIPO = [
    ("Director / Gerente del proyecto", D.GERENTE, "Planifica, controla el avance y el presupuesto, aprueba los cambios internos y conduce el cierre."),
    ("Responsable del proyecto", D.RESPONSABLE, "Analiza requisitos, coordina con el laboratorio, gestiona interesados y valida la maqueta y la capacitación."),
    ("Integrante (desarrollo backend e infraestructura)", D.TICACALA, "Diseña la arquitectura, desarrolla los microservicios principales y despliega en la nube."),
    ("Integrante (desarrollo frontend y pruebas)", D.TTITO, "Desarrolla la maqueta, el aplicativo web y móvil y ejecuta las pruebas funcionales."),
]

RF = [  # (código, requisito del Acta, microservicio / componente que lo cumple)
    ("RF-01", "Gestión de identidad y acceso: cuentas de paciente, personal y médico con permisos distintos; el paciente solo ve lo suyo; registro de auditoría.",
     "ms-usuario-service (cuentas, roles, sesión con JWT) y ms-auditoria-service (registro de acciones)"),
    ("RF-02", "Catálogo público de análisis con precio y preparación, sin cuenta.", "ms-analisis-service (2 instancias con balanceo de carga)"),
    ("RF-03", "Agendamiento de citas con examen y fecha preferida; captura del DNI y correo.", "ms-cita-service"),
    ("RF-04", "Trazabilidad de la muestra: código único y estados con fecha y usuario.", "ms-cita-service (estados) y ms-auditoria-service"),
    ("RF-05", "Resultados: visibles solo después de validados, descarga en PDF e indicación de quién emitió el informe.",
     "ms-resultado-service (validación por un segundo profesional, PDF con código QR)"),
    ("RF-06", "Portal del médico: solo los casos asignados por el laboratorio.", "ms-cita-service y ms-usuario-service (rol MÉDICO)"),
    ("RF-07", "Recuperación de acceso sin exponer la contraseña a nadie.", "ms-usuario-service (enlace de un solo uso enviado por correo)"),
    ("RF-08", "Chat de consulta rápida (horarios, preparación y precios), sin diagnósticos.", "ms-analisis-service (chat de ayuda)"),
    ("CR-01", "Pagos en línea con Yape, Plin, transferencia o en la sede (cambio incorporado, ver sección 2.10).", "ms-pago-service"),
]

RNF = [
    ("RNF-01 Confidencialidad", "HTTPS con certificado de Let's Encrypt (Caddy); sesión en cookie HttpOnly; los resultados exigen iniciar sesión y la verificación pública usa un código único impreso en el QR."),
    ("RNF-02 Disponibilidad", "Servidor en Microsoft Azure encendido las 24 horas; los contenedores se reinician solos y se sacan respaldos de las 6 bases de datos."),
    ("RNF-03 Trazabilidad y no repudio", "Auditoría inmutable encadenada con SHA-256: cada cambio de estado o publicación queda registrado y no puede modificarse."),
    ("RNF-04 Conservación", "La base de datos impide borrar usuarios y resultados (disparadores), conforme a la NTS N.° 139-MINSA/2018/DGAIN."),
    ("RNF-05 Usabilidad", "Pantallas simples, letra legible, pasos guiados y chat de ayuda; pruebas de usabilidad con pacientes previstas en la actividad A20."),
    ("RNF-06 Compatibilidad", "Diseño adaptable a computadora y celular; además se instala como app en Android e iPhone."),
    ("RNF-07 Rendimiento", "Consultas que responden en segundos; el catálogo, la consulta más usada, corre en 2 instancias con balanceo de carga."),
    ("RNF-08 Escalabilidad", "Arquitectura de microservicios: cada servicio escala por separado y se registra en Eureka."),
]

RIESGOS = [
    ("R1", "Acceso indebido a datos de salud", "Alto", "Mitigar", "Autenticación, permisos por rol, HTTPS, SSH solo con llave y pruebas de seguridad (A19).", D.TICACALA),
    ("R2", "Cambios de alcance durante el desarrollo", "Medio", "Mitigar", "Procedimiento formal de control de cambios (sección 4.8).", D.GERENTE),
    ("R3", "Dificultad de uso por personas mayores", "Medio", "Mitigar", "Pruebas de usabilidad con pacientes (A20) y diseño simple.", D.RESPONSABLE),
    ("R4", "Indisponibilidad del portal", "Medio", "Mitigar", "Servidor en la nube, reinicio automático y respaldos de las bases de datos.", D.TICACALA),
    ("R5", "Retraso en la aprobación de la maqueta por el laboratorio", "Medio", "Mitigar", "Reuniones de validación programadas (A07) y reserva de contingencia.", D.RESPONSABLE),
]

CAMBIOS = [
    ("CR-01", "Pagos en línea (Yape, Plin, transferencia y en sede)", "Los pacientes pedían pagar antes de ir a la sede.",
     "Nuevo paquete 1.4.4 y actividad A12; sin cambio de fechas (A12 tiene holgura)."),
    ("CR-02", "Arquitectura de microservicios en lugar de una sola aplicación", "Exigencia académica y escalabilidad (RNF-08).",
     "Nuevos paquetes 1.3.1 a 1.3.4; mismo presupuesto."),
    ("CR-03", "Servidor en Microsoft Azure (Azure for Students) con dominio gratuito cloudapp.azure.com",
     "Reducir el costo del primer año.", "El rubro de servidor y dominio (S/ 1,500.00) queda como reserva si se contrata un dominio .pe."),
    ("CR-04", "App móvil instalable (PWA)", "Uso desde el celular sin publicar en tiendas de aplicaciones.", "Nuevo paquete 1.5.3 y actividad A17."),
]

# Diccionario de la EDT: código -> (descripción, objetivo, actividades, criterio de aceptación, requisitos)
DICC = {
    "1.1.1": ("Documento que autoriza formalmente el proyecto y nombra al director/gerente.",
              "Contar con la autorización del laboratorio y el marco del proyecto.",
              ["Redactar propósito, alcance, entregables, hitos y presupuesto.", "Identificar supuestos, restricciones y riesgos.", "Obtener las firmas."],
              "Acta firmada por el Director del laboratorio y el equipo.", "—"),
    "1.1.2": ("Planes de gestión del alcance, cronograma y costos, y registro de interesados (este informe).",
              "Definir cómo se ejecutará, controlará y cerrará el proyecto.",
              ["Elaborar la EDT y su diccionario.", "Secuenciar actividades y calcular la ruta crítica.", "Estimar costos y fijar la línea base."],
              "Planes revisados y aprobados en el Entregable 1 (19/11/2026).", "Todos"),
    "1.1.3": ("Seguimiento semanal del avance, del costo y de los riesgos.", "Detectar desvíos a tiempo y corregirlos.",
              ["Reunión semanal de avance.", "Actualizar el cronograma y el registro de riesgos.", "Evaluar solicitudes de cambio."],
              "Informes de avance quincenales entregados al Director.", "—"),
    "1.1.4": ("Cierre formal del proyecto.", "Obtener la aceptación final y registrar lo aprendido.",
              ["Acta de cierre firmada.", "Registro de lecciones aprendidas.", "Archivo de la documentación."],
              "Acta de cierre firmada por el Director (12/03/2027).", "—"),
    "1.2.1": ("Requisitos funcionales RF-01 a RF-08 y no funcionales RNF-01 a RNF-08.", "Saber exactamente qué debe hacer el portal.",
              ["Entrevistas con el Director y el personal.", "Revisión del marco normativo (NTS 072, NTS 139, Ley 29733).", "Matriz de trazabilidad de requisitos."],
              "Requisitos validados por el Director y el personal técnico.", "RF-01 a RF-08"),
    "1.2.2": ("Diagramas BPMN 2.0 del proceso actual y del proceso con el portal.", "Entender el proceso del laboratorio y dónde mejora con el portal.",
              ["Modelar el proceso actual (AS-IS).", "Modelar el proceso con el portal (TO-BE).", "Verificar las reglas sintácticas de BPMN."],
              "Diagramas revisados por el personal del laboratorio.", "RF-03, RF-04, RF-05"),
    "1.2.3": ("Maqueta navegable del portal web y de la app móvil.", "Validar la experiencia de uso antes de programar.",
              ["Diseñar pantallas del paciente, personal, médico y administrador.", "Presentar la maqueta al laboratorio.", "Incorporar observaciones."],
              "Maqueta aprobada por el laboratorio (hito del Entregable 1).", "RNF-05, RNF-06"),
    "1.2.4": ("Diseño de la arquitectura de microservicios y de las bases de datos.", "Definir servicios, responsabilidades y comunicación entre ellos.",
              ["Dividir el sistema en 6 microservicios.", "Definir Config Server, Eureka y Gateway.", "Diseñar una base de datos por servicio."],
              "Diagrama de arquitectura aprobado por el equipo.", "RNF-07, RNF-08"),
    "1.3.1": ("Servidor de configuración centralizada (Spring Cloud Config).", "Que cada servicio lea su configuración desde un repositorio Git.",
              ["Crear el proyecto Config Server.", "Publicar la configuración en GitHub.", "Proteger el acceso con usuario y clave."],
              "Los servicios arrancan con la configuración del repositorio.", "RNF-08"),
    "1.3.2": ("Registro y descubrimiento de servicios (Eureka).", "Que los servicios se encuentren sin direcciones fijas.",
              ["Crear el servidor Eureka.", "Registrar cada microservicio.", "Verificar el panel de Eureka."],
              "Todos los servicios aparecen registrados en Eureka.", "RNF-08"),
    "1.3.3": ("Puerta de entrada única de la API (Spring Cloud Gateway).", "Enrutar cada solicitud /api al servicio correcto.",
              ["Definir las rutas.", "Configurar CORS y balanceo de carga.", "Probar el enrutamiento."],
              "Cada ruta /api responde desde su microservicio.", "RNF-07"),
    "1.3.4": ("Bases de datos PostgreSQL y MySQL, una por microservicio.", "Aislar los datos de cada servicio y proteger su integridad.",
              ["Crear las 6 bases.", "Crear disparadores que impiden borrar y modificar registros protegidos.", "Configurar respaldos."],
              "Bases creadas; los disparadores rechazan borrados no permitidos.", "RNF-03, RNF-04"),
    "1.4.1": ("Microservicio de usuarios: registro, inicio de sesión, roles, invitaciones y recuperación de acceso.",
              "Controlar quién entra y qué puede hacer.", ["Registro con confirmación por correo.", "Sesión con JWT en cookie HttpOnly.", "Recuperación de contraseña con enlace de un solo uso."],
              "Cada rol ve solo sus opciones; la contraseña nunca se muestra.", "RF-01, RF-07"),
    "1.4.2": ("Microservicio de catálogo de análisis y chat de ayuda.", "Mostrar precios y preparación y responder dudas frecuentes.",
              ["CRUD del catálogo.", "Consulta pública sin cuenta.", "Chat con respuestas administrativas (sin diagnósticos)."],
              "El catálogo se consulta sin cuenta; el chat no da diagnósticos.", "RF-02, RF-08"),
    "1.4.3": ("Microservicio de citas y trazabilidad de la muestra.", "Registrar la cita y seguir la muestra hasta el resultado.",
              ["Reserva en sede o a domicilio.", "Código único por muestra.", "Estados con fecha y usuario; asignación de médico."],
              "Cada cambio de estado queda registrado con fecha y usuario.", "RF-03, RF-04, RF-06"),
    "1.4.4": ("Microservicio de pagos (cambio CR-01).", "Permitir pagar antes de acudir a la sede.",
              ["Pago con Yape, Plin, transferencia o en sede.", "Reporte del comprobante por el paciente.", "Verificación u observación por caja."],
              "Un pago solo se confirma después de la verificación del personal.", "CR-01"),
    "1.4.5": ("Microservicio de resultados e informe PDF.", "Publicar solo resultados validados y verificables.",
              ["Registro de resultados por el tecnólogo.", "Validación por otro profesional.", "Informe PDF con código QR de verificación."],
              "Quien registra no puede validar; el PDF muestra quién validó.", "RF-05"),
    "1.4.6": ("Microservicio de auditoría.", "Dejar evidencia inalterable de las acciones importantes.",
              ["Registro de cada acción.", "Encadenamiento con SHA-256.", "Verificación de integridad desde el panel del administrador."],
              "La verificación de integridad no encuentra alteraciones.", "RF-01, RNF-03"),
    "1.5.1": ("Portal público: inicio, catálogo, registro, ingreso y verificación de informes.", "Atender a pacientes y visitantes sin cuenta.",
              ["Página de inicio.", "Catálogo con buscador.", "Registro e ingreso."], "Funciona en computadora y celular.", "RF-02, RNF-05, RNF-06"),
    "1.5.2": ("Paneles del paciente, personal, médico y administrador.", "Que cada usuario haga su trabajo desde su panel.",
              ["Panel del paciente (citas, pagos, resultados).", "Panel del personal (agenda, muestras, resultados).", "Paneles del médico y del administrador."],
              "Cada rol completa su flujo sin errores.", "RF-01 a RF-07"),
    "1.5.3": ("Aplicación instalable en el celular (PWA).", "Usar el portal como app con ícono propio.",
              ["Manifiesto e íconos.", "Funcionamiento sin conexión de la pantalla de aviso.", "Botón de instalación."],
              "Se instala en Android e iPhone desde el navegador.", "RNF-06"),
    "1.6.1": ("Pruebas de cada flujo con los cuatro roles.", "Comprobar que el sistema cumple los requisitos.",
              ["Casos de prueba por requisito.", "Ejecución y registro de resultados.", "Corrección de errores."],
              "Todos los casos críticos aprobados.", "RF-01 a RF-08"),
    "1.6.2": ("Pruebas de seguridad antes de producción.", "Reducir el riesgo de acceso indebido (R1).",
              ["Revisión de permisos por rol.", "Pruebas de HTTPS, sesión y CSRF.", "Revisión de puertos y accesos del servidor."],
              "Sin hallazgos críticos abiertos; aprobación del responsable de protección de datos.", "RNF-01"),
    "1.6.3": ("Pruebas de usabilidad con pacientes, incluidos adultos mayores.", "Confirmar que el portal es fácil de usar.",
              ["Tareas guiadas con pacientes reales.", "Registro de dificultades.", "Mejoras de la interfaz."],
              "La mayoría de participantes completa la reserva sin ayuda.", "RNF-05"),
    "1.7.1": ("Publicación del sistema en Microsoft Azure con HTTPS.", "Dejar el portal disponible en internet.",
              ["Crear la máquina virtual y el firewall.", "Instalar con git clone y Docker.", "Configurar HTTPS y respaldos."],
              "El portal responde en https://labvirgen.northcentralus.cloudapp.azure.com.", "RNF-01, RNF-02"),
    "1.7.2": ("Manuales de instalación, configuración y uso.", "Que el laboratorio pueda instalar, configurar y usar el sistema.",
              ["Redactar los manuales con capturas reales.", "Revisarlos con el personal.", "Publicarlos en el repositorio."],
              "Manuales entregados en PDF y Word (Entregable 2).", "—"),
    "1.7.3": ("Capacitación de usuarios y administradores.", "Que el personal use el sistema con autonomía.",
              ["Sesiones por rol.", "Material de capacitación.", "Actas de usuarios y administradores entrenados."],
              "Actas de capacitación firmadas (Entregable 2).", "—"),
}

ESTADO = {  # estado real al 14/12/2026
    "A01": ("Completado", "Acta del 28/09/2026."), "A02": ("Completado", "RF-01 a RF-08 y RNF-01 a RNF-08 en el Acta."),
    "A03": ("Completado", "Este informe."), "A04": ("Completado", "Capítulo 7."),
    "A05": ("Completado", "Prototipo web y móvil (carpeta prototipo/ del repositorio)."), "A06": ("Completado", "Arquitectura de 6 microservicios."),
    "A07": ("Completado", "Maqueta aprobada por el Director del laboratorio (acta del 19/11/2026)."),
    "A08": ("Completado", "Config, Eureka, Gateway y 6 bases de datos."), "A09": ("Completado", "Adelantado."), "A10": ("Completado", "Adelantado."),
    "A11": ("Completado", "Adelantado."), "A12": ("Completado", "Adelantado."), "A13": ("Completado", "Adelantado."),
    "A14": ("Completado", "Adelantado."), "A15": ("Completado", "Adelantado."), "A16": ("Completado", "Adelantado."),
    "A17": ("Completado", "Adelantado."), "A18": ("Completado", "Flujos de los 4 roles probados."),
    "A19": ("En curso", "Verificados HTTPS, permisos por rol y SSH solo con llave; falta la prueba externa."),
    "A20": ("Pendiente", "Programada para febrero de 2027."), "A21": ("Completado", "Publicado en Azure (adelantado)."),
    "A22": ("Completado", "Manuales de instalación, configuración y uso."), "A23": ("Pendiente", "—"), "A24": ("Pendiente", "—"),
}


def hojas_edt():
    return [c for c, _ in D.EDT if c.count(".") == 2]


def costos_por_hoja(act, seg, costos):
    """Costo y actividades de cada paquete de trabajo (las actividades a nivel 1.3 se reparten entre sus 4 paquetes)."""
    res = {h: dict(costo=0.0, acts=[], dias=0) for h in hojas_edt()}
    for a in [x for x in act.values() if x["dur"]] + [seg]:
        total = costos["personal"].get(a["id"], 0) + costos["otros"].get(a["id"], 0)
        destinos = [a["edt"]] if a["edt"] in res else [h for h in res if h.startswith(a["edt"] + ".")]
        for h in destinos:
            res[h]["costo"] += total / len(destinos)
            res[h]["acts"].append(a["id"])
            res[h]["dias"] += a["dur"]
    return res


# ====================================================================== contenido
def construir(m):
    act, orden, seg, fin = D.calcular_cronograma()
    costos = D.calcular_costos(act, seg)
    meses = D.costo_por_mes(act, seg, costos)
    por_hoja = costos_por_hoja(act, seg, costos)
    trabajos = [act[i] for i in orden if act[i]["dur"]]

    m.portada(); m.indice_lugar()

    # ------------------------------------------------------------ 1
    m.h1("Introducción", salto=False)
    m.p("Este informe reúne, en un solo documento, la gestión del proyecto **Portal Web del Laboratorio Clínico Virgen de las "
        "Nieves (LabVirgen)** desarrollada durante el semestre en la asignatura de Gestión de Tecnologías de Información. Aplica "
        "los procesos de la **Guía del PMBOK, 6.ª edición** (Project Management Institute [PMI], 2017) al proyecto real del "
        "equipo **tigers teams**, y lo complementa con el modelado de procesos en **BPMN 2.0**.")
    m.p("Siguiendo la indicación del docente, de las áreas de conocimiento del PMBOK se desarrollan en detalle los **planes de "
        "gestión del alcance (con la EDT y su diccionario), del cronograma y de los costos**, además del Acta de Constitución "
        "mejorada y la gestión de los interesados.")
    m.tabla("Contenido del informe y su relación con el PMBOK", ["Capítulo", "Contenido", "Referencia PMBOK 6.ª ed."], [
        ("2", "Acta de Constitución del Proyecto (Project Charter), versión 2", "4.1 Desarrollar el Acta de Constitución"),
        ("3", "Registro, matriz poder-interés, RACI y plan de involucramiento", "13 Gestión de los Interesados"),
        ("4", "Plan de gestión del alcance, EDT y diccionario de la EDT", "5 Gestión del Alcance"),
        ("5", "Plan de gestión del cronograma, ruta crítica y diagrama de Gantt", "6 Gestión del Cronograma"),
        ("6", "Plan de gestión de los costos, presupuesto y curva S", "7 Gestión de los Costos"),
        ("7", "Modelado del proceso del laboratorio en BPMN 2.0", "Análisis del negocio (insumo de 5.2)"),
        ("8", "Producto final entregado: aplicativo web y móvil en la nube", "5.5 Validar el alcance (evidencia)"),
    ], [1.8, 8.6, 6.6])

    # ------------------------------------------------------------ 2 ACTA
    m.h1("Acta de Constitución del Proyecto (Project Charter)")
    m.p("El Acta original fue preparada el 28/09/2026. Esta **versión 2** conserva su contenido y lo actualiza con lo que "
        "realmente se construyó; los cambios se listan en la sección 2.10.")
    m.h2("Información general")
    m.tabla("Información general del proyecto", ["Campo", "Valor"], [
        ("Nombre del proyecto", "Portal Web del Laboratorio Clínico Virgen de las Nieves (LabVirgen)"),
        ("Propietario", "Laboratorio Clínico Virgen de las Nieves – Servicio Médico de Apoyo de Patología Clínica"),
        ("Preparado por", D.RESPONSABLE),
        ("Director / Gerente del proyecto", D.GERENTE),
        ("Fecha de preparación / versión", "28/09/2026 (versión 1) – 14/12/2026 (versión 2)"),
        ("Duración", "05/10/2026 al 12/03/2027"),
        ("Presupuesto referencial", D.soles(D.PRESUPUESTO)),
    ], [5.5, 11.5])
    m.h2("Propósito del proyecto")
    m.p("Implementar el portal web del **Laboratorio Clínico Virgen de las Nieves**, Servicio Médico de Apoyo de Patología "
        "Clínica, que permita a los pacientes solicitar citas, consultar el catálogo de análisis y descargar sus resultados "
        "validados; y a los médicos especialistas revisar los casos que el laboratorio les asigne, cumpliendo la trazabilidad de "
        "cada muestra y la protección de los datos de salud exigidas por la normativa peruana.")
    m.h2("Alcance: requisitos funcionales")
    m.tabla("Requisitos funcionales y componente que los cumple", ["Código", "Requisito", "Lo cumple"],
            [(a, b, c) for a, b, c in RF], [1.8, 8.6, 6.6], tam=9.5)
    m.p("La información del catálogo la brinda el laboratorio. El chat de consulta rápida **no da diagnósticos ni interpreta "
        "resultados**: solo orienta en temas administrativos.")
    m.h2("Alcance: requisitos no funcionales")
    m.tabla("Requisitos no funcionales y cómo se cumplen", ["Requisito", "Cómo se cumple en el sistema"], RNF, [4.6, 12.4], tam=9.5)
    m.h2("Entregables y fechas")
    m.tabla("Entregables del proyecto", ["Entregable", "Componentes", "Fecha (hito)"], [
        ("Entregable 1", "Plan de gestión del proyecto · Cronograma · Maqueta del portal aprobada", "19/11/2026"),
        ("Entregable 2", "Manual del usuario · Manual técnico · Manual de instalación · Material de capacitación · "
                         "Actas de usuarios y administradores entrenados · Código fuente · Acta de cierre", "04/03/2027"),
        ("Cierre", "Acta de cierre y lecciones aprendidas", "12/03/2027"),
    ], [3, 10.5, 3.5])
    m.h2("Interesados clave y exclusiones")
    m.p("**Interesados clave:** Director del laboratorio, personal técnico y administrativo, médicos especialistas y pacientes "
        "(el detalle completo está en el capítulo 3).")
    m.p("**Exclusiones:** requerimientos posteriores a la etapa de análisis y diseño sin evaluación de cambio; definición de un "
        "nuevo alcance; diagnóstico o interpretación de resultados mediante el chat.")
    m.h2("Supuestos, restricciones y riesgos")
    m.p("**Supuestos:** el laboratorio está categorizado y registrado en RENIPRESS (SUSALUD); el Director y el personal estarán "
        "disponibles para validar requisitos, maqueta y pruebas.")
    m.p("**Restricciones (marco normativo):** D.S. N.° 013-2006-SA; NTS N.° 072-MINSA/DGSP-V.01 (trazabilidad de la muestra); "
        "NTS N.° 139-MINSA/2018/DGAIN (historia clínica); Ley N.° 29733 y su Reglamento D.S. N.° 016-2024-JUS (datos sensibles); "
        "ISO 15189:2022. Un resultado sin validar no puede publicarse. Presupuesto referencial de S/ 50,600.00.")
    m.tabla("Riesgos iniciales y respuesta", ["ID", "Riesgo", "Impacto", "Estrategia", "Respuesta", "Responsable"],
            [(a, b, c, d, e, D.CORTO[f]) for a, b, c, d, e, f in RIESGOS], [1, 3.6, 1.6, 1.8, 6.6, 2.4], tam=9)
    m.h2("Factores críticos de éxito")
    m.vinetas(["Objetivos y requerimientos claramente definidos.", "Seguimiento continuo del avance y de los objetivos.",
               "Perfil adecuado de los participantes para sus roles.", "No agregar requerimientos durante el desarrollo sin evaluación.",
               "Participación y compromiso de los usuarios.", "Documentación total del proyecto."])
    m.h2("Planeamiento de alto nivel")
    m.tabla("Fases del proyecto", ["Fase", "Inicio", "Fin"], [
        ("Inicio", "05/10/2026", "09/10/2026"), ("Análisis y diseño (maqueta en Figma)", "12/10/2026", "19/11/2026"),
        ("Desarrollo", "20/11/2026", "02/02/2027"), ("Pruebas", "03/02/2027", "19/02/2027"),
        ("Implementación y capacitación", "22/02/2027", "04/03/2027"), ("Cierre", "05/03/2027", "12/03/2027"),
    ], [9, 4, 4])
    m.tabla("Presupuesto resumido (Acta)", ["Rubro", "Monto"], [
        ("Personal del proyecto (4 integrantes × 5 meses)", D.soles(D.PERSONAL_TOTAL)),
        ("Servidor, dominio y certificado HTTPS (primer año)", D.soles(1500)),
        ("Pruebas de seguridad y calidad", D.soles(3000)),
        ("Capacitación al personal y manuales impresos", D.soles(1500)),
        ("Contingencia (10 %)", D.soles(D.CONTINGENCIA)),
        ("**Total**", f"**{D.soles(D.PRESUPUESTO)}**"),
    ], [12, 5])
    m.h2("Autoridad, equipo y roles")
    m.tabla("Integrantes del equipo tigers teams", ["Rol", "Integrante", "Responsabilidades"],
            [(a, b, c) for a, b, c in EQUIPO], [4.5, 4.5, 8], tam=9.5)
    m.h2("Control de cambios de la versión 2")
    m.tabla("Cambios incorporados al Acta", ["ID", "Cambio", "Motivo", "Impacto en alcance, tiempo y costo"],
            CAMBIOS, [1.4, 5, 4.6, 6], tam=9.5)
    m.h2("Firmas")
    m.tabla("Firmas del Acta", ["Función", "Nombre", "Firma"],
            [("Director del laboratorio (patrocinador)", "", ""), ("Director / Gerente del proyecto", D.GERENTE, ""),
             ("Responsable del proyecto", D.RESPONSABLE, ""), ("Integrante", D.TTITO, ""), ("Integrante", D.TICACALA, "")],
            [6, 6.5, 4.5])

    # ------------------------------------------------------------ 3 INTERESADOS
    m.h1("Gestión de los interesados")
    m.p("A partir del Acta se identificaron las personas, grupos y organizaciones que pueden influir en el proyecto o verse "
        "afectados por él (PMI, 2017, cap. 13). Este capítulo integra el caso de interesados elaborado por el equipo.")
    caso = Document(G / "fuentes" / "Caso_Interesados_Portal_Laboratorio_Virgen_de_las_Nieves.docx")
    tablas = [[[c.text.strip() for c in r.cells] for r in t.rows] for t in caso.tables]
    m.h2("Registro de interesados")
    m.tabla("Registro de interesados", tablas[0][0], tablas[0][1:], [3.4, 3.6, 5.2, 1.8, 3], tam=8.5)
    m.h2("Matriz poder-interés")
    m.fig(FIG / "poder_interes.png", "Matriz poder-interés de los interesados", ancho=13.5)
    m.tabla("Clasificación de los interesados", ["Cuadrante", "Interesados", "Estrategia general"], [
        ("Gestionar de cerca (poder alto, interés alto)", "Director del laboratorio; Responsable del proyecto; Responsable de "
         "protección de datos; Responsable de calidad / normativa", "Participación activa en decisiones e hitos."),
        ("Mantener satisfechos (poder alto, interés bajo)", "SUSALUD / RENIPRESS", "Asegurar el cumplimiento normativo."),
        ("Mantener informados (poder bajo, interés alto)", "Personal técnico y administrativo; médicos especialistas; pacientes; "
         "proveedor de hosting", "Comunicación frecuente, pruebas y capacitación."),
        ("Monitorear (poder bajo, interés bajo)", "Visitantes del sitio sin cuenta", "Observar el uso del catálogo público."),
    ], [4.6, 7.4, 5], tam=9.5)
    m.h2("Matriz RACI")
    m.p("R = responsable de ejecutar · A = responsable último (aprueba) · C = consultado · I = informado.")
    m.tabla("Matriz RACI", tablas[1][0], tablas[1][1:], [4.4] + [1.575] * 8, tam=8)
    m.h2("Plan de involucramiento")
    m.tabla("Plan de involucramiento de los interesados", tablas[2][0], tablas[2][1:], [0.8, 2.8, 3.6, 1.6, 2.2, 6], tam=8)

    # ------------------------------------------------------------ 4 ALCANCE
    m.h1("Plan de gestión del alcance")
    m.p("El plan de gestión del alcance describe cómo se define, valida y controla el alcance del proyecto (PMI, 2017, cap. 5). "
        "La **línea base del alcance** está formada por el enunciado del alcance (4.3), la EDT (4.4) y el diccionario de la EDT (4.5).")
    m.h2("Procesos de gestión del alcance en el proyecto")
    m.tabla("Cómo se aplica cada proceso del PMBOK", ["Proceso PMBOK", "Cómo se aplica en LabVirgen", "Salida"], [
        ("5.1 Planificar la gestión del alcance", "Se definió este plan al inicio de la fase de análisis.", "Este capítulo"),
        ("5.2 Recopilar requisitos", "Entrevistas al Director y al personal, revisión de la normativa de salud, maqueta y BPMN.", "Requisitos y matriz de trazabilidad"),
        ("5.3 Definir el alcance", "Se redactó el enunciado con entregables, criterios de aceptación y exclusiones.", "Enunciado del alcance"),
        ("5.4 Crear la EDT", "Descomposición orientada a entregables hasta paquetes de trabajo.", "EDT y diccionario"),
        ("5.5 Validar el alcance", "Aceptación formal de cada entregable por el laboratorio con un acta.", "Entregables aceptados"),
        ("5.6 Controlar el alcance", "Toda solicitud de cambio pasa por el procedimiento de la sección 4.8.", "Solicitudes de cambio"),
    ], [4.6, 8.4, 4], tam=9.5)
    m.h2("Requisitos y matriz de trazabilidad")
    m.p("Los requisitos se recopilaron con **entrevistas** al Director y al personal técnico, **revisión documental** de la "
        "normativa (NTS N.° 072, NTS N.° 139, Ley N.° 29733), **prototipos** (maqueta) y **modelado de procesos** (capítulo 7). "
        "La matriz de trazabilidad une cada requisito con el paquete de la EDT que lo construye y con su evidencia.")
    traz = {"RF-01": "1.4.1, 1.4.6", "RF-02": "1.4.2, 1.5.1", "RF-03": "1.4.3, 1.5.2", "RF-04": "1.4.3, 1.4.6", "RF-05": "1.4.5, 1.5.2",
            "RF-06": "1.4.3, 1.5.2", "RF-07": "1.4.1", "RF-08": "1.4.2", "CR-01": "1.4.4, 1.5.2"}
    evid = {"RF-01": "Manual de uso: paneles por rol y auditoría", "RF-02": "Catálogo público en la web", "RF-03": "Reserva de cita",
            "RF-04": "Seguimiento de la muestra", "RF-05": "Informe PDF con QR", "RF-06": "Panel del médico",
            "RF-07": "Recuperación de contraseña por correo", "RF-08": "Chat de ayuda", "CR-01": "Pago con Yape, Plin o transferencia"}
    m.tabla("Matriz de trazabilidad de requisitos", ["Requisito", "Paquetes EDT", "Prueba (actividad)", "Evidencia", "Estado"],
            [(c, traz[c], "A18 Pruebas funcionales", evid[c], "Implementado") for c, _, _ in RF], [2, 2.6, 3.6, 6, 2.8], tam=9)
    m.h2("Enunciado del alcance del proyecto")
    m.ficha([
        ("Descripción del producto", "Aplicativo web y móvil con arquitectura de microservicios (Spring Boot y Spring Cloud), "
         "publicado en Microsoft Azure, para que el laboratorio gestione citas, pagos, muestras y resultados validados, con "
         "trazabilidad y protección de datos de salud."),
        ("Entregables", ["Entregable 1: plan de gestión, cronograma y maqueta aprobada.",
                         "Entregable 2: aplicativo en producción, código fuente, manuales de instalación, configuración y uso, "
                         "material y actas de capacitación.", "Acta de cierre."]),
        ("Criterios de aceptación", ["Todos los requisitos RF-01 a RF-08 funcionan en producción.",
                                      "Ningún resultado se publica sin la validación de un segundo profesional.",
                                      "El portal funciona con HTTPS en computadora y celular.",
                                      "Manuales y código fuente entregados y revisados por el laboratorio."]),
        ("Exclusiones", ["Diagnóstico o interpretación clínica en el chat.", "Integración con equipos analizadores.",
                         "Facturación electrónica ante SUNAT.", "Nuevos requisitos no aprobados por control de cambios."]),
        ("Restricciones", ["Presupuesto de S/ 50,600.00.", "Fin del proyecto el 12/03/2027.", "Normativa de salud y de protección de datos."]),
        ("Supuestos", ["El laboratorio entrega a tiempo la información del catálogo.", "El personal participa en pruebas y capacitación."]),
    ])
    m.p_edt = None
    m.h2("Estructura de Desglose del Trabajo (EDT)")
    m.p("La EDT descompone el trabajo total del proyecto en **7 entregables principales y 27 paquetes de trabajo**. Está "
        "**orientada a entregables** y cumple la **regla del 100 %**: la suma de los paquetes representa todo el trabajo del "
        "proyecto, ni más ni menos. Incluye la gestión del proyecto como un entregable más (1.1).")
    m.fig_horizontal(FIG / "edt.png", "Estructura de Desglose del Trabajo (EDT) del proyecto LabVirgen")
    m.h2("Diccionario de la EDT")
    m.p("Para cada paquete de trabajo se describe qué se entrega, sus actividades, el criterio de aceptación, el responsable, "
        "la duración y el costo estimado (capítulos 5 y 6).")
    resp_hoja = {}
    for a in [x for x in act.values() if x["dur"]] + [seg]:
        destinos = [a["edt"]] if a["edt"] in por_hoja else [h for h in por_hoja if h.startswith(a["edt"] + ".")]
        for h in destinos:
            resp_hoja.setdefault(h, [])
            for r in a["resp"]:
                if r not in resp_hoja[h]:
                    resp_hoja[h].append(r)
    for h in hojas_edt():
        desc, obj, acts, crit, req = DICC[h]
        info = por_hoja[h]
        m.h3(f"{h} {D.NOMBRE_EDT[h]}")
        m.ficha([
            ("Código y nombre", f"**{h} – {D.NOMBRE_EDT[h]}** (entregable {h[:3]} {D.NOMBRE_EDT[h[:3]]})"),
            ("Descripción", desc), ("Objetivo", obj), ("Actividades", acts),
            ("Criterio de aceptación", crit),
            ("Responsable", ", ".join(resp_hoja.get(h, [])) or "—"),
            ("Actividades del cronograma", ", ".join(info["acts"])),
            ("Costo estimado", D.soles(info["costo"])),
            ("Requisitos relacionados", req),
        ])
    m.h2("Validación del alcance")
    m.p("Cada entregable se presenta al Director del laboratorio, quien lo revisa contra sus criterios de aceptación. Si cumple, "
        "se firma un **acta de aceptación**; si no, se registran las observaciones y se corrige antes de volver a presentarlo.")
    m.tabla("Validación de los entregables", ["Entregable", "Quién acepta", "Evidencia de aceptación", "Fecha"], [
        ("Entregable 1 (plan, cronograma, maqueta)", "Director del laboratorio", "Acta de aprobación del Entregable 1", "19/11/2026"),
        ("Aplicativo en producción", "Director y Responsable de protección de datos", "Acta de puesta en producción", "04/03/2027"),
        ("Manuales y capacitación", "Director del laboratorio", "Actas de usuarios y administradores entrenados", "04/03/2027"),
        ("Cierre", "Director del laboratorio", "Acta de cierre", "12/03/2027"),
    ], [5.2, 4.2, 5, 2.6], tam=9.5)
    m.h2("Control del alcance (control de cambios)")
    m.numerada(["Quien detecta la necesidad registra una **solicitud de cambio** (qué, por qué y quién la pide).",
                "El Gerente del proyecto evalúa el impacto en alcance, cronograma, costo y riesgos.",
                "El Director del laboratorio aprueba o rechaza la solicitud (matriz RACI, actividad 13).",
                "Si se aprueba, se actualizan la EDT, el diccionario, el cronograma y el presupuesto, y se informa al equipo.",
                "El cambio queda en el registro de cambios (sección 2.10)."])
    m.nota("Ejemplo real: CR-01 Pagos en línea", "Los pacientes pedían pagar antes de ir a la sede. Se evaluó y se agregó el "
           "paquete **1.4.4 Pagos** (actividad A12). Como A12 tiene holgura, **no cambió la fecha de fin** del proyecto.")

    # ------------------------------------------------------------ 5 CRONOGRAMA
    m.h1("Plan de gestión del cronograma")
    m.p("El plan de gestión del cronograma establece cómo se definen, secuencian, estiman, programan y controlan las "
        "actividades del proyecto (PMI, 2017, cap. 6).")
    m.h2("Metodología")
    m.tabla("Reglas del plan de gestión del cronograma", ["Aspecto", "Definición"], [
        ("Método de programación", "Método de la ruta crítica (CPM) con relaciones fin-inicio."),
        ("Unidad de medida", "Días laborables (lunes a viernes, 8 horas)."),
        ("Calendario", "Se excluyen los feriados nacionales: 08/10/2026, 08/12/2026, 25/12/2026 y 01/01/2027."),
        ("Estimación de duraciones", "Juicio de expertos del equipo y estimación análoga con proyectos académicos previos."),
        ("Umbral de control", "Un retraso mayor a 5 días laborables en un hito obliga a un plan de recuperación."),
        ("Seguimiento", "Reunión semanal; el cronograma se actualiza cada viernes."),
        ("Herramienta", "Cronograma calculado con un script en Python (docs/gestion/datos_gestion.py) a partir de la EDT."),
    ], [4.6, 12.4], tam=9.5)
    m.h2("Lista de actividades, secuencia y duración")
    m.tabla("Actividades del cronograma", ["ID", "EDT", "Actividad", "Días", "Predecesoras", "Responsables"],
            [(a["id"], a["edt"], a["nombre"], str(a["dur"]), ", ".join(a["pred"]) or "—", ", ".join(D.CORTO[r] for r in a["resp"]) or "—")
             for a in [act[i] for i in orden]] +
            [(seg["id"], seg["edt"], seg["nombre"], str(seg["dur"]), "H0", D.CORTO[D.GERENTE] + " (30 %)")],
            [1.1, 1.3, 7.4, 1.2, 2.4, 3.6], tam=8.5)
    m.h2("Cronograma del proyecto")
    m.tabla("Fechas, holgura y ruta crítica", ["ID", "Actividad", "Inicio", "Fin", "Holgura", "Crítica"],
            [(a["id"], a["nombre"], D.f(a["inicio"]), D.f(a["fin"]), str(a["holgura"]), "Sí" if a["critica"] else "")
             for a in [act[i] for i in orden]], [1.1, 8.6, 2.3, 2.3, 1.5, 1.2], tam=8.5)
    m.fig_horizontal(FIG / "gantt.png", "Diagrama de Gantt del proyecto (en rojo, la ruta crítica)")
    m.h2("Ruta crítica")
    crit = [a for a in trabajos if a["critica"]]
    m.p(f"La ruta crítica es la secuencia de actividades sin holgura: si una se retrasa, se retrasa todo el proyecto. Tiene "
        f"**{sum(a['dur'] for a in crit)} días laborables** y va del {D.f(act['A01']['inicio'])} al {D.f(fin)}:")
    m.p(" → ".join(a["id"] for a in crit))
    m.p("Las actividades con mayor holgura (A13 auditoría y A15 portal público, con 20 días) pueden moverse sin afectar el fin "
        "del proyecto; por eso se usaron para absorber el cambio CR-01.")
    m.h2("Hitos")
    m.tabla("Hitos del proyecto", ["Hito", "Fecha", "Criterio"], [
        ("H0 Acta de constitución aprobada", D.f(act["H0"]["fin"]), "Acta firmada"),
        ("H1 Entregable 1", D.f(act["H1"]["fin"]), "Plan, cronograma y maqueta aprobados"),
        ("H2 Entregable 2", D.f(act["H2"]["fin"]), "Aplicativo, manuales, código y actas de capacitación"),
        ("H3 Fin del proyecto", D.f(act["H3"]["fin"]), "Acta de cierre"),
    ], [6, 3, 8])
    m.h2("Control del cronograma: estado al 14/12/2026")
    m.p("El desarrollo avanzó **antes de lo planificado**: el aplicativo ya está publicado en la nube, cuando la línea base lo "
        "preveía para febrero de 2027. Quedan pendientes las actividades que dependen del laboratorio.")
    m.tabla("Estado de las actividades", ["ID", "Actividad", "Fin planificado", "Estado", "Observación"],
            [(a["id"], a["nombre"], D.f(a["fin"]), ESTADO[a["id"]][0], ESTADO[a["id"]][1]) for a in trabajos],
            [1.1, 6.2, 2.4, 2.4, 4.9], tam=8.5)

    # ------------------------------------------------------------ 6 COSTOS
    m.h1("Plan de gestión de los costos")
    m.p("El plan de gestión de los costos define cómo se estiman, presupuestan y controlan los costos del proyecto "
        "(PMI, 2017, cap. 7).")
    m.h2("Metodología")
    m.tabla("Reglas del plan de gestión de los costos", ["Aspecto", "Definición"], [
        ("Moneda y precisión", "Soles (S/), con dos decimales."),
        ("Técnica de estimación", "Ascendente (bottom-up): se estima cada actividad y se suma por paquete de trabajo y por entregable."),
        ("Costo de personal", f"S/ 40,000.00 del Acta repartidos según el esfuerzo de cada actividad: {costos['total_dp']:.1f} "
                              f"días-persona, es decir, **{D.soles(costos['tarifa'])} por día-persona**."),
        ("Otros costos directos", "Servidor y HTTPS, pruebas de seguridad, manuales impresos y capacitación, asignados al paquete que los usa."),
        ("Reserva de contingencia", "10 % de los costos directos (S/ 4,600.00) para los riesgos identificados."),
        ("Umbral de control", "Una variación mayor a ±10 % del costo planificado obliga a analizar la causa e informar al Director."),
        ("Medición del desempeño", "Valor ganado (EVM): VP, VG, CR, CV = VG − CR, SV = VG − VP, CPI = VG / CR, SPI = VG / VP."),
    ], [4.2, 12.8], tam=9.5)
    m.h2("Estimación de costos por actividad")
    filas, tp, to = [], 0, 0
    for a in trabajos + [seg]:
        p_ = costos["personal"].get(a["id"], 0); o_ = costos["otros"].get(a["id"], 0); tp += p_; to += o_
        filas.append((a["id"], a["nombre"], f"{costos['esfuerzo'][a['id']]:.1f}", D.soles(p_), D.soles(o_) if o_ else "—", D.soles(p_ + o_)))
    filas.append(("", "**Total de costos directos**", f"**{costos['total_dp']:.1f}**", f"**{D.soles(tp)}**", f"**{D.soles(to)}**", f"**{D.soles(tp + to)}**"))
    m.tabla("Estimación ascendente por actividad", ["ID", "Actividad", "Días-persona", "Personal", "Otros", "Total"],
            filas, [1.1, 6.9, 1.9, 2.4, 2.1, 2.6], tam=8.5)
    m.h2("Presupuesto por entregable")
    nivel2 = [c for c, _ in D.EDT if c.count(".") == 1]
    tot2 = {c: sum(v["costo"] for h, v in por_hoja.items() if h.startswith(c + ".")) for c in nivel2}
    m.tabla("Presupuesto por entregable de la EDT", ["EDT", "Entregable", "Costo", "% del costo directo"],
            [(c, D.NOMBRE_EDT[c], D.soles(tot2[c]), f"{100 * tot2[c] / 46000:.1f} %") for c in nivel2] +
            [("", "**Costos directos**", f"**{D.soles(sum(tot2.values()))}**", "**100 %**"),
             ("", "Reserva de contingencia (10 %)", D.soles(D.CONTINGENCIA), ""),
             ("", "**Línea base de costos = presupuesto del proyecto**", f"**{D.soles(D.PRESUPUESTO)}**", "")],
            [1.4, 9, 3.6, 3], tam=9.5)
    m.p("El presupuesto coincide exactamente con el del Acta (S/ 50,600.00). No se definió una reserva de gestión adicional.")
    m.h2("Línea base de costos y curva S")
    acum, filas = 0, []
    for (a, mes), v in meses.items():
        acum += v
        filas.append((f"{D.MESES[mes].capitalize()} {a}", D.soles(v), D.soles(acum), f"{100 * acum / 46000:.1f} %"))
    m.tabla("Distribución mensual del costo planificado (VP)", ["Mes", "Costo del mes", "Acumulado", "% acumulado"], filas, [5, 4, 4, 4])
    m.fig(FIG / "curva_s.png", "Curva S de la línea base de costos", ancho=15)
    m.h2("Control de los costos")
    m.p("Cada mes se compara el **valor planificado (VP)** de la tabla anterior con el **valor ganado (VG)**, que es el costo "
        "planificado del trabajo realmente terminado, y con el **costo real (CR)**. Si el CPI o el SPI bajan de 0.90, el Gerente "
        "presenta un plan de acción al Director.")
    m.nota("Observación sobre el costo real del servidor", "El servidor se publicó en Microsoft Azure con la suscripción "
           "**Azure for Students**, cuyo crédito educativo cubre el costo mientras dure. Por eso el rubro de servidor y dominio "
           "(S/ 1,500.00) todavía no se ha gastado.")

    # ------------------------------------------------------------ 7 BPMN
    m.h1("Modelado del proceso del laboratorio en BPMN 2.0")
    m.p("Se modeló el proceso de atención de un análisis clínico con la notación **BPMN 2.0** del Object Management Group (OMG, "
        "2013). Primero el proceso actual, sin portal (AS-IS), y luego el proceso con el portal LabVirgen (TO-BE). Ambos son "
        "diagramas de **colaboración**: el paciente es un participante externo (pool de caja negra) que se comunica con el "
        "laboratorio mediante flujos de mensaje.")
    m.h2("Elementos de la notación utilizados")
    m.tabla("Elementos BPMN 2.0 usados en los diagramas", ["Elemento", "Forma", "Uso en el diagrama"], [
        ("Pool (piscina)", "Rectángulo grande con nombre vertical", "Participantes: Paciente y Laboratorio."),
        ("Lane (carril)", "División del pool", "Roles: sistema, recepción y caja, tecnólogo médico y profesional validador."),
        ("Evento de inicio de mensaje", "Círculo de borde fino con sobre", "La solicitud de cita del paciente inicia el proceso."),
        ("Evento intermedio de mensaje", "Círculo de borde doble con sobre", "Espera el comprobante de pago del paciente."),
        ("Evento de fin", "Círculo de borde grueso", "Resultado publicado."),
        ("Tarea de usuario / servicio / envío / manual", "Rectángulo redondeado con ícono", "Quién o qué realiza el trabajo."),
        ("Compuerta exclusiva (XOR)", "Rombo con X", "¿Pago válido? ¿Resultados conformes?"),
        ("Flujo de secuencia", "Línea continua con flecha llena", "Orden de las tareas dentro del laboratorio."),
        ("Flujo de mensaje", "Línea punteada con círculo y flecha vacía", "Comunicación entre el paciente y el laboratorio."),
        ("Anotación de texto", "Corchete con texto", "Estados de la cita y problemas detectados."),
    ], [4.4, 4.6, 8], tam=9.5)
    m.fig_horizontal(FIG / "bpmn_asis.png", "Proceso actual de atención de un análisis (AS-IS)",
                     encabezado="Proceso actual sin portal (AS-IS)")
    m.tabla("Problemas del proceso actual", ["Problema", "Consecuencia"], [
        ("El paciente acude sin cita y espera en cola", "Pérdida de tiempo y mala experiencia."),
        ("Datos anotados en un cuaderno", "Información difícil de buscar y riesgo de pérdida."),
        ("Rotulado manual de la muestra", "Riesgo de confundir muestras (incumple la trazabilidad de la NTS N.° 072)."),
        ("Transcripción manual de resultados", "Errores de transcripción."),
        ("El paciente vuelve a la sede por su informe", "Segundo viaje y más espera."),
    ], [7, 10])
    m.fig_horizontal(FIG / "bpmn_tobe.png", "Proceso de atención con el portal LabVirgen (TO-BE)",
                     encabezado="Proceso con el portal LabVirgen (TO-BE)")
    m.tabla("Descripción del proceso TO-BE", ["Paso", "Carril", "Qué ocurre"], [
        ("1", "Sistema", "El paciente reserva en el portal; el sistema registra la cita, genera la orden VN-… y envía las indicaciones."),
        ("2", "Recepción y caja", "Llega el comprobante de pago y caja lo verifica. Si no es válido, lo observa y espera otro."),
        ("3", "Tecnólogo médico", "El paciente acude con su orden; se toma la muestra con un código único y se procesa."),
        ("4", "Tecnólogo médico", "Se registran los resultados (estado: en validación)."),
        ("5", "Profesional validador", "Otro profesional revisa. Si no está conforme, devuelve para corrección; si lo está, valida y firma."),
        ("6", "Sistema", "Se genera el informe PDF con código QR, se notifica al paciente por correo y termina el proceso."),
    ], [1.3, 3.8, 11.9], tam=9.5)
    m.tabla("Mejoras del proceso con el portal", ["Problema (AS-IS)", "Solución (TO-BE)"], [
        ("Colas y atención sin cita", "Reserva en línea con fecha preferida."),
        ("Pago en efectivo en la sede", "Pago previo con Yape, Plin o transferencia, verificado por caja."),
        ("Rotulado manual", "Código único por muestra y estados con fecha y usuario."),
        ("Transcripción en papel", "Registro digital y validación por un segundo profesional."),
        ("Volver a la sede por el informe", "Informe PDF con QR descargable y verificable desde el celular."),
    ], [7, 10])
    m.h2("Verificación sintáctica")
    m.vinetas(["Los flujos de secuencia no cruzan el límite de un pool; la comunicación con el paciente usa solo flujos de mensaje.",
               "Cada compuerta exclusiva tiene sus salidas etiquetadas (Sí / No) y condiciones que no se superponen.",
               "Hay un evento de inicio y un evento de fin; todas las tareas tienen al menos una entrada y una salida.",
               "El ciclo de corrección (No: devolver para corrección) vuelve a una tarea anterior del mismo pool.",
               "Los nombres de las tareas usan verbo en infinitivo más objeto (por ejemplo, «Verificar el pago»)."])

    m.h2("Caso práctico 6 de la Guía BPMN: evaluación de hipotecas (Mortgage Co.)")
    m.p("Como práctica de la notación, se desarrolló el **caso 6** de la Guía BPMN del curso: el proceso de solicitud de crédito "
        "hipotecario de la entidad financiera Mortgage Co. El diagrama aplica los cinco pasos de la guía: participantes, inicio "
        "por mensaje, espera con temporizador adjunto no interrumpible, evaluación con compuerta exclusiva, y notificación y cierre.")
    m.tabla("Requerimientos del caso 6 y cómo se representan", ["N.°", "Requerimiento", "Elemento BPMN usado"], [
        ("1", "El proceso inicia cuando el cliente envía una solicitud de información.", "Evento de inicio de mensaje «Pedido recibido»"),
        ("2", "Mortgage Co. envía el paquete de formularios oficiales al cliente.", "Tarea de envío «Enviar formulario» y flujo de mensaje"),
        ("3", "Si pasan 7 días sin respuesta, se envía un recordatorio por correo sin cancelar la espera.",
         "Tarea de recepción «Esperar formulario» con temporizador adjunto NO interrumpible (borde discontinuo) y tarea «Enviar recordatorio»"),
        ("4", "Con el formulario completo, Riesgos evalúa la capacidad crediticia.", "Tarea de usuario «Realizar evaluación de riesgo» en el carril de Evaluación de riesgos"),
        ("5", "Si se aprueba se envía la oferta; si no, una carta de rechazo; luego termina.",
         "Compuerta exclusiva «¿Hipoteca aprobada?», «No» como flujo predeterminado y dos eventos de fin"),
    ], [1, 7.6, 8.4], tam=9)
    m.fig_horizontal(FIG / "bpmn_caso6.png", "Caso práctico 6: proceso de evaluación de hipotecas de Mortgage Co. (BPMN 2.0)")

    # ------------------------------------------------------------ 8 PRODUCTO FINAL
    m.h1("Producto final del proyecto")
    m.p("Este capítulo muestra el resultado de los paquetes de trabajo 1.5 (aplicativo web y móvil) y 1.7.1 (despliegue en la "
        "nube) de la EDT. Todas las imágenes son **capturas reales del sistema final**: las del portal público se tomaron del "
        f"sitio publicado en Microsoft Azure (**{gm.WEB}**) el 14/12/2026; las de los paneles, del mismo sistema con pacientes "
        "de ejemplo, para no mostrar datos reales de salud.")
    m.h2("Portal público publicado en la nube")
    m.figura([PROD / "az_inicio.png"], "Página de inicio del aplicativo publicado en Azure", alto_max=10)
    m.figura([PROD / "az_analisis.png"], "Catálogo público de análisis con precios y preparación (RF-02)", alto_max=10)
    m.figura([PROD / "az_mov_inicio.png", PROD / "az_mov_analisis.png"], "El mismo portal en el celular (diseño adaptable, RNF-06)", alto_max=11)
    m.h2("Panel del paciente")
    m.figura([PROD / "fin_pac_panel.png"], "Panel del paciente: citas, estado de la muestra y pagos (RF-03, RF-04)", alto_max=10)
    m.figura([PROD / "fin_pac_informe.png"], "Informe de resultados validado, descargable en PDF con código QR (RF-05)", alto_max=10)
    m.h2("Panel del personal del laboratorio")
    m.figura([PROD / "fin_per_agenda.png"], "Agenda del laboratorio: recepción de muestras y seguimiento por estado (RF-04)", alto_max=10)
    m.figura([PROD / "fin_per_pagos.png"], "Verificación de pagos con Yape, Plin y transferencia (cambio CR-01)", alto_max=10)
    m.figura([PROD / "fin_per_validar.png"], "Validación de resultados por un segundo profesional (RF-05)", alto_max=10)
    m.h2("Paneles del médico y del administrador")
    m.figura([PROD / "fin_med_panel.png"], "Panel del médico: solo los casos que el laboratorio le asignó (RF-06)", alto_max=10)
    m.figura([PROD / "fin_adm_auditoria.png"], "Auditoría inmutable encadenada con SHA-256 (RF-01, RNF-03)", alto_max=10)
    m.h2("Aplicación instalada en el celular")
    m.figura([PROD / "fin_mov_panel.png", PROD / "fin_mov_informe.png"], "App instalada en el celular: panel del paciente e informe (paquete 1.5.3)", alto_max=11)
    m.h2("Arquitectura y repositorio")
    m.fig(ARQ / "fig01-arquitectura.png", "Arquitectura de microservicios del aplicativo (paquetes 1.3 y 1.4)", ancho=16)
    m.tabla("Dónde está cada entregable del proyecto", ["Entregable", "Ubicación"], [
        ("Aplicativo web y móvil", gm.WEB),
        ("Código fuente (rama microservicios)", gm.GIT),
        ("Este informe de gestión", "Carpeta docs/gestion/ del repositorio"),
        ("Manuales de instalación, configuración y uso", "Carpeta docs/manuales/ del repositorio"),
    ], [6, 11])

    # ------------------------------------------------------------ 9 CONCLUSIONES
    m.h1("Conclusiones")
    m.numerada_simple([
        "El Acta de Constitución dio el marco del proyecto y su versión 2 registra, con control de cambios, cómo evolucionó el alcance "
        "sin perder la trazabilidad con los requisitos originales.",
        "La EDT orientada a entregables (7 entregables y 27 paquetes de trabajo) y su diccionario permitieron asignar responsables, "
        "duraciones y costos a cada parte del trabajo, cumpliendo la regla del 100 %.",
        f"El cronograma calculado con el método de la ruta crítica termina el {D.f(fin)}, igual que el Acta, y respeta los hitos del "
        "19/11/2026 y del 04/03/2027. La holgura de algunas actividades permitió absorber el cambio CR-01 sin mover la fecha de fin.",
        "La estimación ascendente de costos reproduce exactamente el presupuesto del Acta (S/ 50,600.00) y deja una línea base mensual "
        "(curva S) para controlar el proyecto con valor ganado.",
        "El modelado BPMN mostró los problemas del proceso actual y cómo el portal los resuelve: reserva y pago en línea, código único "
        "por muestra, validación por un segundo profesional e informe verificable con QR.",
        "El producto final cumple la línea base del alcance: el aplicativo web y móvil funciona en Microsoft Azure con HTTPS y su "
        "código y documentación están en GitHub.",
    ])
    m.h1("Recomendaciones y lecciones aprendidas")
    m.vinetas([
        "Firmar las actas de aceptación de cada entregable apenas se presenten, como se hizo con la maqueta (A07), para no dejar hitos sin evidencia.",
        "Ejecutar las pruebas de usabilidad con adultos mayores antes de la capacitación, porque pueden generar cambios en la interfaz.",
        "Mantener el procedimiento de control de cambios: el cambio CR-01 mostró que una buena evaluación evita retrasar el proyecto.",
        "Actualizar el cronograma cada semana y medir el valor ganado cada mes, porque el desarrollo adelantado debe reflejarse en el SPI.",
        "Lección aprendida: dividir el sistema en microservicios facilitó repartir el trabajo entre los integrantes y probar cada parte por separado.",
        "Lección aprendida: modelar el proceso en BPMN antes de programar evitó errores en el flujo de pago y de validación.",
    ])

    # ------------------------------------------------------------ referencias
    m.h1("Referencias")
    refs = [
        "Congreso de la República del Perú. (2011). *Ley N.° 29733, Ley de Protección de Datos Personales*. Diario Oficial El Peruano.",
        "International Organization for Standardization. (2022). *ISO 15189:2022 Medical laboratories — Requirements for quality and competence*. ISO.",
        "Ministerio de Justicia y Derechos Humanos. (2024). *Decreto Supremo N.° 016-2024-JUS, Reglamento de la Ley N.° 29733*. Diario Oficial El Peruano.",
        "Ministerio de Salud. (2018). *NTS N.° 139-MINSA/2018/DGAIN: Norma Técnica de Salud para la Gestión de la Historia Clínica* (R.M. N.° 214-2018/MINSA).",
        "Ministerio de Salud. (s. f.). *NTS N.° 072-MINSA/DGSP-V.01: Norma Técnica de Salud de la Unidad Productora de Servicios de Patología Clínica*.",
        "Object Management Group. (2013). *Business Process Model and Notation (BPMN), Version 2.0.2*. https://www.omg.org/spec/BPMN/2.0.2/",
        "Project Management Institute. (2017). *La guía de los fundamentos para la dirección de proyectos (Guía del PMBOK)* (6.ª ed.). Project Management Institute.",
    ]
    for r_ in refs:
        p = m.p(r_.replace("*", ""))
        p.paragraph_format.left_indent = gm.Cm(1.0); p.paragraph_format.first_line_indent = gm.Cm(-1.0)
        p.alignment = gm.WD_ALIGN_PARAGRAPH.LEFT


def main():
    figuras_gestion.figura_edt(); figuras_gestion.figura_poder_interes(); figuras_gestion.figura_gantt()
    figuras_gestion.figura_curva_s(); figuras_gestion.figura_bpmn_asis(); figuras_gestion.figura_bpmn_tobe(); figuras_gestion.figura_bpmn_caso6()
    inf = Informe("Informe final de gestión del proyecto",
                  "Acta de constitución, gestión de interesados, planes de alcance, cronograma y costos, BPMN y producto final.",
                  "Informe_Final_Gestion_LabVirgen")
    inf.guardar(construir)


if __name__ == "__main__":
    main()
