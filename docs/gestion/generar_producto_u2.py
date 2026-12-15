#!/usr/bin/env python3
"""Producto de la II unidad: los 4 entregables que pide el docente, en un solo documento (Word y PDF).

  1. Acta de constitución del proyecto.
  2. Plan de gestión del alcance: EDT y diccionario de la EDT.
  3. Plan de gestión del tiempo: cronograma.
  4. Plan de gestión de costos: costos por recurso.

Uso:  python3 docs/gestion/generar_producto_u2.py
Lee los mismos datos que el informe final (datos_gestion.py), así las cifras siempre coinciden.
"""
import sys
from datetime import timedelta
from pathlib import Path

G = Path(__file__).resolve().parent
sys.path.insert(0, str(G))

import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

import datos_gestion as D            # noqa: E402
import figuras_gestion as FG         # noqa: E402
import generar_informe as GI         # noqa: E402

gm = GI.gm
FIG = GI.FIG

# ====================================================================== recursos
PERSONAS = [D.GERENTE, D.RESPONSABLE, D.TICACALA, D.TTITO]
ROL = {D.GERENTE: "Director / Gerente del proyecto", D.RESPONSABLE: "Responsable del proyecto",
       D.TICACALA: "Desarrollador backend e infraestructura", D.TTITO: "Desarrollador frontend y pruebas"}

# Recursos materiales y servicios (código EDT -> recurso). Los montos son los del Acta.
MATERIALES = [
    ("M1", "Servidor en la nube, dominio y certificado HTTPS", "Servicio", "año", 1, 1500.00, "1.7.1",
     "Máquina virtual en Microsoft Azure (2 vCPU, 8 GB), IP pública y certificado Let's Encrypt."),
    ("M2", "Servicio externo de pruebas de seguridad y calidad", "Servicio", "servicio", 1, 3000.00, "1.6.2",
     "Revisión independiente de permisos, sesión, HTTPS y puertos antes de producción."),
    ("M3", "Impresión y anillado de manuales", "Material", "juego", 5, 100.00, "1.7.2",
     "Manuales de instalación, configuración y uso para el laboratorio."),
    ("M4", "Material y sesiones de capacitación", "Material", "sesión", 4, 250.00, "1.7.3",
     "Material impreso, refrigerio y ambiente para capacitar a cada rol."),
]
PLURAL = {"juego": "juegos", "sesión": "sesiones", "año": "años", "servicio": "servicios"}
SIN_COSTO = [
    ("Computadoras del equipo", "Equipo", "Propias de cada integrante (no se cargan al proyecto)."),
    ("Software de desarrollo", "Software", "Java 21, Spring Boot, React, PostgreSQL, MySQL, Docker y Git: libres y gratuitos."),
    ("Repositorio de código", "Servicio", "GitHub (plan gratuito)."),
    ("Diseño de la maqueta", "Software", "Figma (plan educativo gratuito)."),
    ("Correo del sistema", "Servicio", "Cuenta de Gmail con contraseña de aplicación (gratuita)."),
]


def dias_laborables(a):
    d, dias = a["inicio"], []
    while d <= a["fin"]:
        if D.es_laborable(d):
            dias.append(d)
        d += timedelta(days=1)
    return dias


def costos_recursos():
    """Costo de personal por integrante y actividad, y costo de cada recurso por mes."""
    act, orden, seg, fin = D.calcular_cronograma()
    c = D.calcular_costos(act, seg)
    trabajos = [act[i] for i in orden if act[i]["dur"]] + [seg]
    por_act = {}          # id -> {recurso: costo}
    dias_p = {p: 0.0 for p in PERSONAS}
    for a in trabajos:
        fila = {}
        for p in a["resp"]:
            fila[p] = c["personal"][a["id"]] / len(a["resp"])
            dias_p[p] += a["dur"] * a["dedic"]
        for cod, *_, edt, _ in MATERIALES:
            if a["id"] == next(x["id"] for x in trabajos if x["edt"] == edt):
                fila[cod] = fila.get(cod, 0) + next(m[4] * m[5] for m in MATERIALES if m[0] == cod)
        por_act[a["id"]] = fila
    total = {}
    for fila in por_act.values():
        for k, v in fila.items():
            total[k] = total.get(k, 0) + v
    mes = {}              # (año, mes) -> {recurso: costo}
    for a in trabajos:
        dias = dias_laborables(a)
        for k, v in por_act[a["id"]].items():
            for d in dias:
                mes.setdefault((d.year, d.month), {}).setdefault(k, 0)
                mes[(d.year, d.month)][k] += v / len(dias)
    return dict(act=act, orden=orden, seg=seg, fin=fin, c=c, trabajos=trabajos, por_act=por_act,
                total=total, dias=dias_p, mes=dict(sorted(mes.items())))


# ====================================================================== figuras nuevas
COLOR = {D.GERENTE: "#1F3A5F", D.RESPONSABLE: "#3F6E9A", D.TICACALA: "#6F98BF", D.TTITO: "#A9C2DB", "MAT": "#B3261E"}


def figura_costo_por_recurso(R):
    nombres = [(D.CORTO[p] + " (personal)", R["total"][p], COLOR[p]) for p in PERSONAS]
    nombres += [(m[1].split(",")[0] if m[0] != "M1" else "Servidor, dominio y HTTPS", R["total"][m[0]], COLOR["MAT"]) for m in MATERIALES]
    nombres.sort(key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.tick_params(labelsize=10.5)
    ax.barh([n for n, _, _ in nombres], [v for _, v, _ in nombres], color=[c for _, _, c in nombres])
    for i, (_, v, _) in enumerate(nombres):
        ax.text(v + 150, i, D.soles(v), va="center", fontsize=10.5)
    ax.set_xlim(0, max(v for _, v, _ in nombres) * 1.22)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel("Soles (S/)"); ax.grid(axis="x", color="#eee")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=COLOR[D.GERENTE], label="Recursos humanos"), Patch(color=COLOR["MAT"], label="Materiales y servicios")],
              loc="lower right", frameon=False)
    FG.guardar(fig, "costo_por_recurso")


def figura_costo_recurso_mes(R):
    meses = list(R["mes"])
    etiquetas = [f"{D.MESES[m][:3].capitalize()} {a}" for a, m in meses]
    fig, ax = plt.subplots(figsize=(11, 5.6))
    base = [0.0] * len(meses)
    series = [(D.CORTO[p], [R["mes"][k].get(p, 0) for k in meses], COLOR[p]) for p in PERSONAS]
    series.append(("Materiales y servicios", [sum(v for r, v in R["mes"][k].items() if r.startswith("M")) for k in meses], COLOR["MAT"]))
    for nombre, valores, color in series:
        ax.bar(etiquetas, valores, bottom=base, color=color, label=nombre)
        base = [b + v for b, v in zip(base, valores)]
    for x, y in zip(etiquetas, base):
        ax.text(x, y + 150, D.soles(y), ha="center", fontsize=8.6)
    ax.set_ylabel("Soles (S/)"); ax.set_ylim(0, max(base) * 1.15)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(axis="y", color="#eee"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), frameon=False, ncol=5)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    FG.guardar(fig, "costo_recurso_mes")


# ====================================================================== documento
class Producto(GI.Informe):
    def h1(self, texto, salto=True):
        """Igual que en los manuales, pero sin la tabla de enlaces bajo el capítulo 1."""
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


def construir(m):
    R = costos_recursos()
    act, orden, seg, fin, costos = R["act"], R["orden"], R["seg"], R["fin"], R["c"]
    trabajos = R["trabajos"]
    reales = [a for a in trabajos if a["id"] != seg["id"]]
    por_hoja = GI.costos_por_hoja(act, seg, costos)
    tarifa = costos["tarifa"]

    m.portada(); m.indice_lugar()

    # ------------------------------------------------------------ presentación
    m.sin_numero("Presentación")
    m.p("Este documento es el **producto de la segunda unidad** de la asignatura de Gestión de Tecnologías de Información. "
        "Aplica la **Guía del PMBOK, 6.ª edición** (Project Management Institute [PMI], 2017) al proyecto del equipo: el "
        "**Portal Web del Laboratorio Clínico Virgen de las Nieves (LabVirgen)**, un aplicativo web y móvil con arquitectura de "
        "microservicios publicado en la nube.")
    m.p("Contiene los cuatro entregables solicitados por el docente, en el mismo orden:")
    m.tabla("Entregables solicitados y dónde se encuentran", ["N.°", "Entregable solicitado", "Contenido en este documento", "PMBOK 6.ª ed."], [
        ("1", "Acta de constitución del proyecto", "Capítulo 1: acta completa, versión 2, con control de cambios y firmas", "4.1"),
        ("2", "Plan de gestión del alcance", "Capítulo 2: plan, enunciado del alcance, **EDT** (2.4) y **diccionario de la EDT** (2.5)", "5.1 – 5.4"),
        ("3", "Plan de gestión del tiempo", "Capítulo 3: actividades, secuencia, duraciones, **cronograma**, Gantt, ruta crítica e hitos", "6.1 – 6.5"),
        ("4", "Plan de gestión de costos", "Capítulo 4: recursos, tarifas, **costos por recurso**, presupuesto y línea base", "7.1 – 7.3"),
    ], [1.2, 4.4, 9, 2.4], tam=9.5)
    m.p("Todas las cifras salen de una misma fuente de datos (EDT, actividades y costos), por lo que el acta, la EDT, el "
        "cronograma y el presupuesto **coinciden entre sí**: 7 entregables, 27 paquetes de trabajo, inicio el 05/10/2026, fin el "
        f"{D.f(fin)} y presupuesto de {D.soles(D.PRESUPUESTO)}.")

    # ============================================================ 1 ACTA
    m.h1("Acta de constitución del proyecto")
    m.p("El Acta de Constitución autoriza formalmente el proyecto y da al Director del proyecto la autoridad para usar los "
        "recursos (PMI, 2017, sección 4.1). El acta original es del 28/09/2026; esta **versión 2** conserva su contenido y lo "
        "actualiza con los cambios aprobados durante el semestre (sección 1.12).")
    m.h2("Información general")
    m.tabla("Información general del proyecto", ["Campo", "Valor"], [
        ("Nombre del proyecto", "Portal Web del Laboratorio Clínico Virgen de las Nieves (LabVirgen)"),
        ("Patrocinador / cliente", "Laboratorio Clínico Virgen de las Nieves – Servicio Médico de Apoyo de Patología Clínica"),
        ("Director / Gerente del proyecto", D.GERENTE),
        ("Responsable del proyecto", D.RESPONSABLE),
        ("Equipo", "tigers teams (4 integrantes)"),
        ("Fecha de preparación / versión", "28/09/2026 (versión 1) – 14/12/2026 (versión 2)"),
        ("Duración", f"05/10/2026 al {D.f(fin)}"),
        ("Presupuesto", D.soles(D.PRESUPUESTO)),
    ], [5.5, 11.5])
    m.h2("Justificación del proyecto")
    m.p("Hoy el laboratorio atiende citas por teléfono o en ventanilla, registra las muestras en cuadernos y entrega los "
        "resultados impresos en la sede. Esto obliga al paciente a ir dos veces, causa demoras y dificulta demostrar quién hizo "
        "cada paso con cada muestra, como exige la NTS N.° 072-MINSA/DGSP-V.01. El proyecto digitaliza ese proceso protegiendo "
        "los datos de salud según la Ley N.° 29733.")
    m.h2("Propósito y objetivos")
    m.p("**Propósito:** implementar el portal web del laboratorio para que los pacientes reserven citas, consulten el catálogo "
        "de análisis, paguen y descarguen sus resultados validados, y para que los médicos revisen los casos que el laboratorio "
        "les asigne, con trazabilidad de cada muestra y protección de los datos.")
    m.tabla("Objetivos medibles del proyecto", ["Objetivo", "Indicador de éxito", "Meta"], [
        ("Alcance", "Requisitos RF-01 a RF-08 funcionando en producción", "100 %"),
        ("Tiempo", "Fin del proyecto con el acta de cierre firmada", f"{D.f(fin)}"),
        ("Costo", "Costo real frente al presupuesto", f"≤ {D.soles(D.PRESUPUESTO)}"),
        ("Calidad", "Resultados publicados sin validación de un segundo profesional", "0"),
        ("Satisfacción", "Pacientes que completan una reserva sin ayuda en la prueba de usabilidad", "≥ 80 %"),
    ], [3, 10, 4], tam=9.5)
    m.h2("Requisitos de alto nivel")
    m.tabla("Requisitos funcionales y componente que los cumple", ["Código", "Requisito", "Lo cumple"],
            [(a, b, c) for a, b, c in GI.RF], [1.8, 8.6, 6.6], tam=9)
    m.tabla("Requisitos no funcionales", ["Requisito", "Cómo se cumple"], GI.RNF, [4.6, 12.4], tam=9)
    m.h2("Descripción de alto nivel y límites")
    m.p("**Incluye:** el aplicativo web y móvil (6 microservicios, Config Server, Eureka, API Gateway y 6 bases de datos), su "
        "publicación en la nube con HTTPS, los manuales de instalación, configuración y uso, y la capacitación del personal.")
    m.p("**No incluye:** diagnóstico o interpretación de resultados en el chat; integración con los equipos analizadores; "
        "facturación electrónica ante SUNAT; requisitos nuevos que no pasen por el control de cambios.")
    m.h2("Entregables e hitos")
    m.tabla("Resumen de hitos", ["Hito", "Entregables", "Fecha"], [
        ("H0 Acta aprobada", "Acta de constitución firmada", D.f(act["H0"]["fin"])),
        ("H1 Entregable 1", "Plan de gestión del proyecto · Cronograma · Maqueta del portal aprobada", D.f(act["H1"]["fin"])),
        ("H2 Entregable 2", "Aplicativo en producción · Código fuente · Manuales de instalación, configuración y uso · "
                            "Material y actas de capacitación", D.f(act["H2"]["fin"])),
        ("H3 Cierre", "Acta de cierre y lecciones aprendidas", D.f(act["H3"]["fin"])),
    ], [3.4, 10.6, 3])
    m.h2("Presupuesto resumido")
    m.tabla("Presupuesto aprobado", ["Rubro", "Monto"], [
        ("Personal del proyecto (4 integrantes)", D.soles(D.PERSONAL_TOTAL)),
        ("Servidor, dominio y certificado HTTPS (primer año)", D.soles(1500)),
        ("Pruebas de seguridad y calidad", D.soles(3000)),
        ("Manuales impresos", D.soles(500)),
        ("Capacitación al personal", D.soles(1000)),
        ("**Costos directos**", f"**{D.soles(46000)}**"),
        ("Reserva de contingencia (10 %)", D.soles(D.CONTINGENCIA)),
        ("**Presupuesto total**", f"**{D.soles(D.PRESUPUESTO)}**"),
    ], [12, 5])
    m.h2("Interesados clave")
    m.tabla("Interesados clave del proyecto", ["Interesado", "Interés en el proyecto", "Influencia"], [
        ("Director del laboratorio (patrocinador)", "Aprueba el proyecto, los entregables y los cambios", "Alta"),
        ("Personal técnico y administrativo", "Usará el sistema a diario (agenda, muestras, pagos, resultados)", "Media"),
        ("Médicos especialistas", "Revisar los casos asignados", "Media"),
        ("Pacientes", "Reservar, pagar y recibir sus resultados sin ir dos veces", "Baja"),
        ("Responsable de protección de datos", "Cumplimiento de la Ley N.° 29733", "Alta"),
        ("SUSALUD / RENIPRESS", "Cumplimiento normativo del establecimiento", "Alta"),
    ], [5.4, 8.6, 3], tam=9.5)
    m.h2("Supuestos, restricciones y riesgos")
    m.p("**Supuestos:** el laboratorio está registrado en RENIPRESS; el Director y el personal estarán disponibles para validar "
        "requisitos, maqueta y pruebas; el laboratorio entrega a tiempo los datos del catálogo.")
    m.p("**Restricciones:** presupuesto de S/ 50,600.00; fin el 12/03/2027; D.S. N.° 013-2006-SA; NTS N.° 072-MINSA/DGSP-V.01; "
        "NTS N.° 139-MINSA/2018/DGAIN; Ley N.° 29733 y D.S. N.° 016-2024-JUS; ISO 15189:2022. Ningún resultado puede publicarse "
        "sin validación.")
    m.tabla("Riesgos de alto nivel", ["ID", "Riesgo", "Impacto", "Respuesta", "Responsable"],
            [(a, b, c, e, D.CORTO[f]) for a, b, c, _, e, f in GI.RIESGOS], [1, 4, 1.6, 8, 2.4], tam=9)
    m.h2("Equipo, roles y autoridad")
    m.tabla("Equipo del proyecto", ["Rol", "Integrante", "Responsabilidades"],
            [(a, b, c) for a, b, c in GI.EQUIPO], [4.5, 4.5, 8], tam=9.5)
    m.p("**Autoridad del Director del proyecto:** asigna el trabajo al equipo, administra el presupuesto hasta el límite de la "
        "reserva de contingencia y aprueba cambios internos que no modifiquen el alcance, la fecha de fin ni el presupuesto. Los "
        "demás cambios los aprueba el Director del laboratorio.")
    m.h2("Requisitos de aprobación")
    m.p("El proyecto se considera exitoso cuando el Director del laboratorio firma el acta de aceptación del Entregable 2 y el "
        "acta de cierre, con todos los requisitos funcionando en producción y dentro del presupuesto aprobado.")
    m.h2("Control de cambios de la versión 2")
    m.tabla("Cambios aprobados e incorporados al acta", ["ID", "Cambio", "Motivo", "Impacto"], GI.CAMBIOS, [1.4, 5, 4.6, 6], tam=9)
    m.h2("Firmas de aprobación")
    m.tabla("Firmas del acta", ["Función", "Nombre", "Firma"],
            [("Director del laboratorio (patrocinador)", "", ""), ("Director / Gerente del proyecto", D.GERENTE, ""),
             ("Responsable del proyecto", D.RESPONSABLE, ""), ("Integrante", D.TICACALA, ""), ("Integrante", D.TTITO, "")],
            [6, 6.5, 4.5])

    # ============================================================ 2 ALCANCE
    m.h1("Plan de gestión del alcance")
    m.p("El plan de gestión del alcance describe cómo se define, valida y controla el alcance (PMI, 2017, cap. 5). La **línea "
        "base del alcance** está formada por el enunciado del alcance (2.3), la EDT (2.4) y el diccionario de la EDT (2.5).")
    m.h2("Cómo se gestiona el alcance")
    m.tabla("Procesos de gestión del alcance aplicados", ["Proceso PMBOK", "Cómo se aplica en LabVirgen", "Salida"], [
        ("5.1 Planificar la gestión del alcance", "Se elaboró este plan al inicio de la fase de análisis.", "Este capítulo"),
        ("5.2 Recopilar requisitos", "Entrevistas al Director y al personal, revisión de la normativa, maqueta y modelado BPMN.", "Requisitos y matriz de trazabilidad"),
        ("5.3 Definir el alcance", "Enunciado con entregables, criterios de aceptación y exclusiones.", "Enunciado del alcance"),
        ("5.4 Crear la EDT", "Descomposición orientada a entregables hasta paquetes de trabajo.", "EDT y diccionario"),
        ("5.5 Validar el alcance", "El Director del laboratorio acepta cada entregable con un acta.", "Entregables aceptados"),
        ("5.6 Controlar el alcance", "Toda solicitud de cambio sigue el procedimiento de la sección 2.7.", "Solicitudes de cambio"),
    ], [4.6, 8.4, 4], tam=9.5)
    m.h2("Requisitos y matriz de trazabilidad")
    traz = {"RF-01": "1.4.1, 1.4.6", "RF-02": "1.4.2, 1.5.1", "RF-03": "1.4.3, 1.5.2", "RF-04": "1.4.3, 1.4.6", "RF-05": "1.4.5, 1.5.2",
            "RF-06": "1.4.3, 1.5.2", "RF-07": "1.4.1", "RF-08": "1.4.2", "CR-01": "1.4.4, 1.5.2"}
    evid = {"RF-01": "Paneles por rol y auditoría", "RF-02": "Catálogo público en la web", "RF-03": "Reserva de cita",
            "RF-04": "Seguimiento de la muestra", "RF-05": "Informe PDF con QR", "RF-06": "Panel del médico",
            "RF-07": "Recuperación de contraseña por correo", "RF-08": "Chat de ayuda", "CR-01": "Pago con Yape, Plin o transferencia"}
    m.tabla("Matriz de trazabilidad de requisitos", ["Requisito", "Paquetes EDT", "Se prueba en", "Evidencia"],
            [(c, traz[c], "A18 Pruebas funcionales", evid[c]) for c, _, _ in GI.RF], [2.2, 3, 4.2, 7.6], tam=9)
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
    m.h2("Estructura de Desglose del Trabajo (EDT)")
    m.p("La EDT descompone todo el trabajo del proyecto en **7 entregables y 27 paquetes de trabajo**. Está **orientada a "
        "entregables**, incluye la gestión del proyecto como un entregable más (1.1) y cumple la **regla del 100 %**: la suma de "
        "los paquetes es todo el trabajo del proyecto, ni más ni menos. La figura está en la página siguiente, en hoja horizontal; "
        "la tabla muestra la misma EDT en forma de esquema.")
    filas = []
    for c, n in D.EDT:
        nivel = c.count(".")
        filas.append((f"**{c}**" if nivel < 2 else c, ("**" + n + "**") if nivel < 2 else n,
                      ["Proyecto", "Entregable", "Paquete de trabajo"][nivel]))
    m.tabla("EDT en forma de esquema", ["Código", "Elemento de la EDT", "Nivel"], filas, [2.2, 10.3, 4.5], tam=9)
    m.fig_horizontal(FIG / "edt.png", "Estructura de Desglose del Trabajo (EDT) del proyecto LabVirgen",
                     encabezado=None)
    m.h2("Diccionario de la EDT")
    m.p("El diccionario describe cada paquete de trabajo: qué se entrega, sus actividades, el criterio de aceptación, el "
        "responsable, las actividades del cronograma (capítulo 3) y su costo (capítulo 4).")
    resp_hoja = {}
    for a in trabajos:
        destinos = [a["edt"]] if a["edt"] in por_hoja else [h for h in por_hoja if h.startswith(a["edt"] + ".")]
        for h in destinos:
            resp_hoja.setdefault(h, [])
            for r in a["resp"]:
                if r not in resp_hoja[h]:
                    resp_hoja[h].append(r)
    for h in GI.hojas_edt():
        desc, obj, acts, crit, req = GI.DICC[h]
        info = por_hoja[h]
        m.h3(f"{h} {D.NOMBRE_EDT[h]}")
        m.ficha([
            ("Código y nombre", f"**{h} – {D.NOMBRE_EDT[h]}** (entregable {h[:3]} {D.NOMBRE_EDT[h[:3]]})"),
            ("Descripción", desc), ("Objetivo", obj), ("Trabajo a realizar", acts),
            ("Criterio de aceptación", crit),
            ("Responsable", ", ".join(resp_hoja.get(h, [])) or "—"),
            ("Actividades del cronograma", ", ".join(info["acts"])),
            ("Costo estimado", D.soles(info["costo"])),
            ("Requisitos relacionados", req),
        ])
    m.h2("Validación del alcance")
    m.tabla("Validación de los entregables", ["Entregable", "Quién acepta", "Evidencia de aceptación", "Fecha"], [
        ("Entregable 1 (plan, cronograma, maqueta)", "Director del laboratorio", "Acta de aprobación del Entregable 1", "19/11/2026"),
        ("Aplicativo en producción", "Director y Responsable de protección de datos", "Acta de puesta en producción", "04/03/2027"),
        ("Manuales y capacitación", "Director del laboratorio", "Actas de usuarios y administradores entrenados", "04/03/2027"),
        ("Cierre", "Director del laboratorio", "Acta de cierre", "12/03/2027"),
    ], [5.2, 4.2, 5, 2.6], tam=9.5)
    m.h2("Control del alcance")
    m.numerada(["Quien detecta la necesidad registra una **solicitud de cambio** (qué, por qué y quién la pide).",
                "El Director del proyecto evalúa el impacto en alcance, cronograma, costo y riesgos.",
                "El Director del laboratorio aprueba o rechaza la solicitud.",
                "Si se aprueba, se actualizan la EDT, el diccionario, el cronograma y el presupuesto, y se informa al equipo.",
                "El cambio queda en el registro de cambios del acta (sección 1.12)."])
    m.nota("Ejemplo: CR-01 Pagos en línea", "Los pacientes pedían pagar antes de ir a la sede. Se agregó el paquete **1.4.4 "
           "Pagos** (actividad A12). Como A12 tiene holgura, **no cambió la fecha de fin** del proyecto.")

    # ============================================================ 3 TIEMPO
    m.h1("Plan de gestión del tiempo (cronograma)")
    m.p("El plan de gestión del tiempo establece cómo se definen, secuencian, estiman, programan y controlan las actividades del "
        "proyecto (PMI, 2017, cap. 6). Su resultado principal es el **cronograma**.")
    m.h2("Reglas del plan")
    m.tabla("Reglas del plan de gestión del tiempo", ["Aspecto", "Definición"], [
        ("Método de programación", "Método de la ruta crítica (CPM) con relaciones fin-inicio."),
        ("Unidad de medida", "Días laborables (lunes a viernes, 8 horas por día)."),
        ("Calendario", "Se excluyen los feriados nacionales: 08/10/2026, 08/12/2026, 25/12/2026 y 01/01/2027."),
        ("Estimación de duraciones", "Juicio de expertos del equipo y estimación análoga con proyectos académicos previos."),
        ("Umbral de control", "Un retraso mayor a 5 días laborables en un hito obliga a un plan de recuperación."),
        ("Seguimiento", "Reunión semanal; el cronograma se actualiza cada viernes."),
    ], [4.6, 12.4], tam=9.5)
    m.h2("Actividades, secuencia y duración")
    m.p("Cada paquete de trabajo de la EDT se descompone en actividades. Las predecesoras indican qué debe terminar antes de "
        "que una actividad empiece. Los hitos (H) duran cero días.")
    m.tabla("Lista de actividades", ["ID", "EDT", "Actividad", "Días", "Predecesoras", "Responsables"],
            [(a["id"], a["edt"], a["nombre"], str(a["dur"]), ", ".join(a["pred"]) or "—", ", ".join(D.CORTO[r] for r in a["resp"]) or "—")
             for a in [act[i] for i in orden]] +
            [(seg["id"], seg["edt"], seg["nombre"], str(seg["dur"]), "H0", D.CORTO[D.GERENTE] + " (30 %)")],
            [1.1, 1.3, 7.4, 1.2, 2.4, 3.6], tam=8.5)
    m.h2("Cronograma del proyecto")
    m.tabla("Cronograma: fechas, holgura y ruta crítica", ["ID", "Actividad", "Inicio", "Fin", "Holgura", "Crítica"],
            [(a["id"], a["nombre"], D.f(a["inicio"]), D.f(a["fin"]), str(a["holgura"]), "Sí" if a["critica"] else "")
             for a in [act[i] for i in orden]], [1.1, 8.6, 2.3, 2.3, 1.5, 1.2], tam=8.5)
    m.fig_horizontal(FIG / "gantt.png", "Diagrama de Gantt del proyecto (en rojo, la ruta crítica)")
    m.h2("Ruta crítica")
    crit = [a for a in reales if a["critica"]]
    m.p(f"La ruta crítica es la cadena de actividades sin holgura: si una se retrasa, se retrasa todo el proyecto. Suma "
        f"**{sum(a['dur'] for a in crit)} días laborables**, del {D.f(act['A01']['inicio'])} al {D.f(fin)}:")
    m.p("**" + " → ".join(a["id"] for a in crit) + "**")
    m.p("Las actividades con más holgura (A13 auditoría y A15 portal público) pueden moverse sin afectar el fin del proyecto; "
        "por eso absorbieron el cambio CR-01.")
    m.h2("Hitos")
    m.tabla("Hitos del proyecto", ["Hito", "Fecha", "Criterio de cumplimiento"], [
        ("H0 Acta de constitución aprobada", D.f(act["H0"]["fin"]), "Acta firmada"),
        ("H1 Entregable 1", D.f(act["H1"]["fin"]), "Plan, cronograma y maqueta aprobados"),
        ("H2 Entregable 2", D.f(act["H2"]["fin"]), "Aplicativo, manuales, código y actas de capacitación"),
        ("H3 Fin del proyecto", D.f(act["H3"]["fin"]), "Acta de cierre"),
    ], [6, 3, 8])
    m.h2("Avance al 14/12/2026")
    m.p("El desarrollo va **adelantado**: el aplicativo ya está publicado en la nube, cuando el cronograma lo preveía para "
        "febrero de 2027. Quedan pendientes las actividades que dependen del laboratorio (usabilidad, capacitación y cierre).")
    est = {}
    for a in reales:
        est[GI.ESTADO[a["id"]][0]] = est.get(GI.ESTADO[a["id"]][0], 0) + 1
    m.tabla("Resumen del avance", ["Estado", "Actividades"],
            [(k, str(v)) for k, v in est.items()] + [("**Total**", f"**{len(reales)}**")], [10, 7])

    # ============================================================ 4 COSTOS
    m.h1("Plan de gestión de costos")
    m.p("El plan de gestión de costos define cómo se estiman, presupuestan y controlan los costos del proyecto (PMI, 2017, "
        "cap. 7). Como pide el docente, la estimación se presenta **por recurso**: cuánto cuesta cada persona, cada material y "
        "cada servicio que el proyecto necesita.")
    m.h2("Reglas del plan")
    m.tabla("Reglas del plan de gestión de costos", ["Aspecto", "Definición"], [
        ("Moneda y precisión", "Soles (S/), con dos decimales."),
        ("Técnica de estimación", "Ascendente (bottom-up): se estima el costo de cada recurso en cada actividad y se suma."),
        ("Recursos humanos", f"Se valoriza el día-persona (8 horas). El fondo de personal del acta ({D.soles(D.PERSONAL_TOTAL)}) "
                             f"entre el esfuerzo total ({costos['total_dp']:.1f} días-persona) da **{D.soles(tarifa)} por día-persona**."),
        ("Materiales y servicios", "Precio de mercado por unidad, cargado al paquete de trabajo que lo usa."),
        ("Reserva de contingencia", "10 % de los costos directos (S/ 4,600.00) para los riesgos identificados."),
        ("Umbral de control", "Una variación mayor a ±10 % obliga a analizar la causa e informar al Director del laboratorio."),
        ("Medición del desempeño", "Valor ganado: CV = VG − CR, CPI = VG / CR, SPI = VG / VP."),
    ], [4.2, 12.8], tam=9.5)
    m.h2("Recursos del proyecto")
    m.p("Se identificaron tres tipos de recursos: **humanos** (los cuatro integrantes), **materiales y servicios** con costo, y "
        "recursos **sin costo** para el proyecto.")
    m.tabla("Recursos humanos", ["Código", "Recurso", "Rol", "Unidad", "Tarifa"],
            [(f"RH{i}", p, ROL[p], "día-persona", D.soles(tarifa)) for i, p in enumerate(PERSONAS, 1)],
            [1.6, 4.6, 5.2, 2.4, 3.2], tam=9.5)
    m.tabla("Materiales y servicios con costo", ["Código", "Recurso", "Tipo", "Unidad", "Costo unitario", "Descripción"],
            [(c, n, t, u, D.soles(cu), d) for c, n, t, u, _, cu, _, d in MATERIALES], [1.4, 4, 1.8, 1.8, 2.4, 5.6], tam=9)
    m.tabla("Recursos sin costo para el proyecto", ["Recurso", "Tipo", "Observación"], SIN_COSTO, [4.4, 2.2, 10.4], tam=9.5)

    m.h2("Costos por recurso")
    m.p("La tabla principal del plan: cantidad usada de cada recurso, su costo unitario y su costo total.")
    filas, tot = [], 0
    for i, p in enumerate(PERSONAS, 1):
        v = R["total"][p]; tot += v
        filas.append((f"RH{i}", p, "Humano", f"{R['dias'][p]:.1f} días-persona", D.soles(tarifa), D.soles(v), f"{100 * v / 46000:.1f} %"))
    for c, n, t, u, cant, cu, _, _ in MATERIALES:
        v = R["total"][c]; tot += v
        filas.append((c, n, t, f"{cant} {PLURAL.get(u, u) if cant > 1 else u}", D.soles(cu), D.soles(v), f"{100 * v / 46000:.1f} %"))
    filas.append(("", "**Total de costos directos**", "", "", "", f"**{D.soles(tot)}**", "**100 %**"))
    m.tabla("Costos por recurso", ["Código", "Recurso", "Tipo", "Cantidad", "Costo unitario", "Costo total", "%"],
            filas, [1.3, 4.6, 1.7, 3.2, 2.2, 2.4, 1.6], tam=9)
    m.fig(FIG / "costo_por_recurso.png", "Costo total de cada recurso", ancho=15.5)
    rh = sum(R["total"][p] for p in PERSONAS)
    m.p(f"Los **recursos humanos** representan {D.soles(rh)} ({100 * rh / 46000:.0f} % de los costos directos): el mayor costo "
        "del proyecto es el trabajo del equipo. El recurso con más carga es el Responsable del proyecto, porque participa en "
        "requisitos, maqueta, portal público, paneles, pruebas de usabilidad y capacitación.")

    m.h2("Costo de cada recurso por actividad")
    m.p("La matriz reparte el costo de cada actividad entre los recursos que la ejecutan (cuando una actividad tiene dos "
        "responsables, su costo se divide en partes iguales).")
    cab = ["ID", "Actividad"] + [D.CORTO[p] for p in PERSONAS] + ["Mat. y serv.", "Total"]
    filas, sum_col = [], {k: 0.0 for k in PERSONAS + ["M"]}
    for a in trabajos:
        f_ = R["por_act"][a["id"]]
        mat = sum(v for k, v in f_.items() if k.startswith("M"))
        vals = [f_.get(p, 0) for p in PERSONAS]
        for p, v in zip(PERSONAS, vals):
            sum_col[p] += v
        sum_col["M"] += mat
        filas.append([a["id"], a["nombre"]] + [f"{v:,.2f}" if v else "—" for v in vals] + [f"{mat:,.2f}" if mat else "—", f"{sum(vals) + mat:,.2f}"])
    filas.append(["", "**Total**"] + [f"**{sum_col[p]:,.2f}**" for p in PERSONAS] + [f"**{sum_col['M']:,.2f}**", f"**{sum(sum_col.values()):,.2f}**"])
    m.tabla("Matriz de costos por recurso y actividad (S/)", cab, filas, [1, 5.4, 1.75, 1.75, 1.75, 1.75, 1.8, 1.8], tam=7.5)

    m.h2("Costo por recurso en el tiempo")
    meses = list(R["mes"])
    cab = ["Mes"] + [D.CORTO[p] for p in PERSONAS] + ["Mat. y serv.", "Total del mes", "Acumulado"]
    filas, acum = [], 0
    for k in meses:
        fila = R["mes"][k]
        mat = sum(v for r, v in fila.items() if r.startswith("M"))
        t = sum(fila.values()); acum += t
        filas.append([f"{D.MESES[k[1]].capitalize()} {k[0]}"] + [f"{fila.get(p, 0):,.2f}" for p in PERSONAS] + [f"{mat:,.2f}", f"{t:,.2f}", f"{acum:,.2f}"])
    m.tabla("Costo planificado de cada recurso por mes (S/)", cab, filas, [2.6, 1.8, 1.8, 1.8, 1.8, 2.1, 2.5, 2.6], tam=8)
    m.fig(FIG / "costo_recurso_mes.png", "Costo planificado por mes, según recurso", ancho=15.5)
    m.p("La mayor parte del gasto se concentra entre noviembre de 2026 y febrero de 2027, cuando se desarrollan los "
        "microservicios y los paneles. Esta distribución mensual es la **línea base de costos** con la que se controla el proyecto.")

    m.doc.add_paragraph().add_run().add_break(gm.WD_BREAK.PAGE)
    m.h2("Presupuesto del proyecto")
    nivel2 = [c for c, _ in D.EDT if c.count(".") == 1]
    tot2 = {c: sum(v["costo"] for h, v in por_hoja.items() if h.startswith(c + ".")) for c in nivel2}
    m.tabla("Presupuesto por entregable de la EDT", ["EDT", "Entregable", "Costo", "%"],
            [(c, D.NOMBRE_EDT[c], D.soles(tot2[c]), f"{100 * tot2[c] / 46000:.1f} %") for c in nivel2] +
            [("", "**Costos directos (suma de los recursos)**", f"**{D.soles(sum(tot2.values()))}**", "**100 %**"),
             ("", "Reserva de contingencia (10 %)", D.soles(D.CONTINGENCIA), ""),
             ("", "**Presupuesto total del proyecto**", f"**{D.soles(D.PRESUPUESTO)}**", "")],
            [1.4, 9.4, 3.6, 2.6], tam=9.5)
    m.p("La suma por recurso y la suma por entregable dan el mismo resultado (S/ 46,000.00), y con la reserva de contingencia "
        "se llega exactamente al presupuesto del acta: **S/ 50,600.00**.")
    m.h2("Control de los costos")
    m.p("Cada mes se compara el costo planificado (sección 4.5) con el **valor ganado** (costo planificado del trabajo realmente "
        "terminado) y con el **costo real**. Si el CPI o el SPI bajan de 0.90, el Director del proyecto presenta un plan de "
        "acción al Director del laboratorio.")
    m.nota("Observación sobre el servidor", "El servidor se publicó con la suscripción **Azure for Students**, cuyo crédito "
           "educativo cubre el costo por ahora. Por eso el recurso M1 (S/ 1,500.00) todavía no se ha gastado y queda como reserva "
           "para el primer año de operación del laboratorio.")

    # ------------------------------------------------------------ conclusiones y referencias
    m.h1("Conclusiones")
    m.numerada_simple([
        "El Acta de Constitución autorizó el proyecto y su versión 2 registra, con control de cambios, cómo evolucionó el alcance.",
        "La EDT orientada a entregables (7 entregables y 27 paquetes) y su diccionario definen todo el trabajo del proyecto, con "
        "responsable, criterio de aceptación y costo para cada paquete.",
        f"El cronograma, calculado con el método de la ruta crítica, termina el {D.f(fin)}, igual que el acta, y respeta los "
        "hitos del 19/11/2026 y del 04/03/2027.",
        f"La estimación de costos por recurso suma {D.soles(46000)} de costos directos; con la reserva de contingencia del 10 % "
        f"se obtiene el presupuesto aprobado de {D.soles(D.PRESUPUESTO)}. El trabajo del equipo es el {100 * rh / 46000:.0f} % del costo.",
    ])
    m.h1("Referencias")
    refs = [
        "Congreso de la República del Perú. (2011). Ley N.° 29733, Ley de Protección de Datos Personales. Diario Oficial El Peruano.",
        "International Organization for Standardization. (2022). ISO 15189:2022 Medical laboratories — Requirements for quality and competence. ISO.",
        "Ministerio de Salud. (2018). NTS N.° 139-MINSA/2018/DGAIN: Norma Técnica de Salud para la Gestión de la Historia Clínica.",
        "Ministerio de Salud. (s. f.). NTS N.° 072-MINSA/DGSP-V.01: Norma Técnica de Salud de la Unidad Productora de Servicios de Patología Clínica.",
        "Project Management Institute. (2017). La guía de los fundamentos para la dirección de proyectos (Guía del PMBOK) (6.ª ed.). Project Management Institute.",
    ]
    for r_ in refs:
        p = m.p(r_)
        p.paragraph_format.left_indent = gm.Cm(1.0); p.paragraph_format.first_line_indent = gm.Cm(-1.0)
        p.alignment = gm.WD_ALIGN_PARAGRAPH.LEFT


def main():
    R = costos_recursos()
    FG.figura_edt(); FG.figura_gantt()
    figura_costo_por_recurso(R); figura_costo_recurso_mes(R)
    doc = Producto("Producto de la II unidad: plan de gestión del proyecto",
                   "Acta de constitución y planes de gestión del alcance, del tiempo y de los costos.",
                   "Producto_II_Unidad_Gestion_LabVirgen")
    doc.guardar(construir)


if __name__ == "__main__":
    main()
