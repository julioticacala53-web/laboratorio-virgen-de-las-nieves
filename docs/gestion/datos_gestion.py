"""Datos del plan de gestión del proyecto LabVirgen: EDT, diccionario, cronograma (con ruta crítica) y costos.

Las figuras (figuras_gestion.py) y el informe (generar_informe.py) leen todo desde aquí, así las cifras
siempre coinciden. Base: Acta de Constitución del proyecto (28/09/2026) y Guía del PMBOK, 6.ª edición.
"""
from datetime import date, timedelta

# ------------------------------------------------------------------ equipo (Acta, sección I)
GERENTE = "Iquise Vargas Alex Sandro"
RESPONSABLE = "Chipana Masco Jhon Alex"
TTITO = "Ttito Aroquipa Yoni Boris"
TICACALA = "Ticacala Mamani Julio Smith"
CORTO = {GERENTE: "Iquise", RESPONSABLE: "Chipana", TTITO: "Ttito", TICACALA: "Ticacala"}

# ------------------------------------------------------------------ calendario laboral
INICIO = date(2026, 10, 5)
FIN_ACTA = date(2027, 3, 12)
# Feriados nacionales del Perú que caen en días laborables dentro del proyecto
FERIADOS = {date(2026, 10, 8), date(2026, 12, 8), date(2026, 12, 25), date(2027, 1, 1)}


def es_laborable(d):
    return d.weekday() < 5 and d not in FERIADOS


def siguiente_laborable(d):
    while not es_laborable(d):
        d += timedelta(days=1)
    return d


def sumar_laborables(d, n):
    """Fecha de fin de una tarea de n días laborables que empieza en d (d incluido)."""
    d = siguiente_laborable(d)
    contados = 1
    while contados < n:
        d += timedelta(days=1)
        if es_laborable(d):
            contados += 1
    return d


def laborables_entre(a, b):
    n, d = 0, a
    while d <= b:
        n += es_laborable(d)
        d += timedelta(days=1)
    return n


# ------------------------------------------------------------------ EDT (orientada a entregables)
EDT = [
    ("1", "Portal Web LabVirgen"),
    ("1.1", "Gestión del proyecto"),
    ("1.1.1", "Acta de constitución"),
    ("1.1.2", "Plan de gestión del proyecto"),
    ("1.1.3", "Seguimiento y control"),
    ("1.1.4", "Cierre del proyecto"),
    ("1.2", "Análisis y diseño"),
    ("1.2.1", "Requisitos (RF y RNF)"),
    ("1.2.2", "Modelo de procesos BPMN"),
    ("1.2.3", "Maqueta en Figma"),
    ("1.2.4", "Arquitectura de microservicios"),
    ("1.3", "Infraestructura de microservicios"),
    ("1.3.1", "Config Server"),
    ("1.3.2", "Eureka Server"),
    ("1.3.3", "API Gateway"),
    ("1.3.4", "Bases de datos"),
    ("1.4", "Microservicios de negocio"),
    ("1.4.1", "Usuarios e identidad"),
    ("1.4.2", "Catálogo y chat"),
    ("1.4.3", "Citas y trazabilidad"),
    ("1.4.4", "Pagos"),
    ("1.4.5", "Resultados e informe PDF"),
    ("1.4.6", "Auditoría"),
    ("1.5", "Aplicativo web y móvil"),
    ("1.5.1", "Portal público"),
    ("1.5.2", "Paneles por rol"),
    ("1.5.3", "App móvil instalable"),
    ("1.6", "Pruebas"),
    ("1.6.1", "Pruebas funcionales"),
    ("1.6.2", "Pruebas de seguridad"),
    ("1.6.3", "Pruebas de usabilidad"),
    ("1.7", "Implementación"),
    ("1.7.1", "Despliegue en la nube"),
    ("1.7.2", "Manuales"),
    ("1.7.3", "Capacitación"),
]
NOMBRE_EDT = dict(EDT)

# ------------------------------------------------------------------ actividades del cronograma
# (id, código EDT, nombre, duración en días laborables, predecesoras, responsables, dedicación)
# dedicación = fracción de la jornada (1 = tiempo completo); se usa para el costo de personal.
# Los hitos tienen duración 0.
ACTIVIDADES = [
    ("A01", "1.1.1", "Elaborar y aprobar el Acta de constitución", 4, [], [GERENTE, RESPONSABLE], 1),
    ("H0", "1.1.1", "Hito: Acta de constitución aprobada", 0, ["A01"], [], 0),
    ("A02", "1.2.1", "Levantar y validar los requisitos RF-01 a RF-08", 10, ["H0"], [RESPONSABLE, TTITO], 1),
    ("A03", "1.1.2", "Elaborar el plan de gestión (alcance, tiempo, costos, interesados)", 10, ["H0"], [GERENTE], 1),
    ("A04", "1.2.2", "Modelar los procesos del laboratorio en BPMN", 5, ["A02"], [RESPONSABLE], 1),
    ("A05", "1.2.3", "Diseñar la maqueta del portal en Figma", 14, ["A02"], [TTITO, RESPONSABLE], 1),
    ("A06", "1.2.4", "Diseñar la arquitectura de microservicios", 9, ["A04"], [TICACALA], 1),
    ("A07", "1.2.3", "Validar y aprobar la maqueta con el laboratorio", 5, ["A05"], [RESPONSABLE, GERENTE], 1),
    ("H1", "1.1.2", "Hito: Entregable 1 (plan, cronograma y maqueta aprobada)", 0, ["A03", "A06", "A07"], [], 0),
    ("A08", "1.3", "Construir Config Server, Eureka, Gateway y bases de datos", 10, ["H1"], [TICACALA], 1),
    ("A09", "1.4.1", "Desarrollar el microservicio de usuarios e identidad", 10, ["A08"], [TICACALA], 1),
    ("A10", "1.4.2", "Desarrollar el microservicio de catálogo y chat", 8, ["A08"], [TTITO], 1),
    ("A11", "1.4.3", "Desarrollar el microservicio de citas y trazabilidad", 12, ["A09", "A10"], [TICACALA], 1),
    ("A12", "1.4.4", "Desarrollar el microservicio de pagos", 8, ["A09"], [TTITO], 1),
    ("A13", "1.4.6", "Desarrollar el microservicio de auditoría", 8, ["A09"], [RESPONSABLE], 1),
    ("A14", "1.4.5", "Desarrollar el microservicio de resultados e informe PDF", 10, ["A11"], [TICACALA], 1),
    ("A15", "1.5.1", "Desarrollar el portal público (inicio, catálogo, registro)", 10, ["A10"], [RESPONSABLE], 1),
    ("A16", "1.5.2", "Desarrollar los paneles por rol", 14, ["A11", "A12"], [TTITO, RESPONSABLE], 1),
    ("A17", "1.5.3", "Convertir el portal en app móvil instalable", 4, ["A16"], [TTITO], 1),
    ("A18", "1.6.1", "Ejecutar las pruebas funcionales", 7, ["A13", "A14", "A15", "A17"], [TTITO, TICACALA], 1),
    ("A19", "1.6.2", "Ejecutar las pruebas de seguridad", 5, ["A18"], [TICACALA], 1),
    ("A20", "1.6.3", "Ejecutar las pruebas de usabilidad con pacientes", 6, ["A18"], [RESPONSABLE, TTITO], 1),
    ("A21", "1.7.1", "Desplegar en Microsoft Azure con HTTPS", 3, ["A19", "A20"], [TICACALA], 1),
    ("A22", "1.7.2", "Elaborar los manuales de instalación, configuración y uso", 5, ["A19", "A20"], [GERENTE, TTITO], 1),
    ("A23", "1.7.3", "Capacitar a usuarios y administradores (actas)", 4, ["A21", "A22"], [RESPONSABLE, GERENTE], 1),
    ("H2", "1.7", "Hito: Entregable 2 (manuales, código fuente y actas)", 0, ["A23"], [], 0),
    ("A24", "1.1.4", "Cerrar el proyecto y registrar lecciones aprendidas", 6, ["H2"], [GERENTE, RESPONSABLE], 1),
    ("H3", "1.1.4", "Hito: Fin del proyecto", 0, ["A24"], [], 0),
]
# Seguimiento y control: esfuerzo de nivel (LOE) del gerente durante todo el proyecto
SEGUIMIENTO = ("A00", "1.1.3", "Seguimiento y control del proyecto (reuniones e informes)", [GERENTE], 0.3)


def calcular_cronograma():
    """Método de la ruta crítica (CPM) sobre días laborables. Devuelve dict id -> datos."""
    act = {a[0]: dict(id=a[0], edt=a[1], nombre=a[2], dur=a[3], pred=a[4], resp=a[5], dedic=a[6]) for a in ACTIVIDADES}
    orden = [a[0] for a in ACTIVIDADES]
    # índice de días laborables desde el inicio
    dias = []
    d = siguiente_laborable(INICIO)
    while d <= FIN_ACTA + timedelta(days=60):
        if es_laborable(d):
            dias.append(d)
        d += timedelta(days=1)
    # pasada hacia adelante (ES/EF como índices de día laborable; EF exclusivo)
    for i in orden:
        a = act[i]
        a["es"] = max((act[p]["ef"] for p in a["pred"]), default=0)
        a["ef"] = a["es"] + a["dur"]
    fin = max(a["ef"] for a in act.values())
    # pasada hacia atrás
    for i in reversed(orden):
        a = act[i]
        suc = [act[j] for j in orden if i in act[j]["pred"]]
        a["lf"] = min((s["ls"] for s in suc), default=fin)
        a["ls"] = a["lf"] - a["dur"]
        a["holgura"] = a["ls"] - a["es"]
        a["critica"] = a["holgura"] == 0
    for a in act.values():
        a["inicio"] = dias[a["es"]] if a["dur"] else dias[max(a["es"] - 1, 0)]
        a["fin"] = dias[a["ef"] - 1] if a["dur"] else a["inicio"]
    seg = dict(id=SEGUIMIENTO[0], edt=SEGUIMIENTO[1], nombre=SEGUIMIENTO[2], resp=SEGUIMIENTO[3], dedic=SEGUIMIENTO[4],
               pred=["H0"], inicio=act["H0"]["fin"] + timedelta(days=3), fin=act["H2"]["fin"], critica=False, holgura=None)
    seg["dur"] = laborables_entre(seg["inicio"], seg["fin"])
    return act, orden, seg, dias[fin - 1]


# ------------------------------------------------------------------ costos (Acta, planeamiento de alto nivel)
PERSONAL_TOTAL = 40000.00           # 4 integrantes × 5 meses
OTROS = [  # (código EDT, concepto, monto)
    ("1.7.1", "Servidor, dominio y certificado HTTPS (primer año)", 1500.00),
    ("1.6.2", "Pruebas de seguridad y calidad", 3000.00),
    ("1.7.2", "Manuales impresos", 500.00),
    ("1.7.3", "Capacitación al personal (material y sesiones)", 1000.00),
]
CONTINGENCIA = 4600.00              # 10 % de los costos directos
PRESUPUESTO = 50600.00


def calcular_costos(act, seg):
    """Reparte el costo de personal por esfuerzo (días-persona) y suma los demás costos por paquete."""
    trabajos = [a for a in act.values() if a["dur"]] + [seg]
    esfuerzo = {a["id"]: a["dur"] * len(a["resp"]) * a["dedic"] for a in trabajos}
    total_dp = sum(esfuerzo.values())
    tarifa = PERSONAL_TOTAL / total_dp
    por_act = {}
    for a in trabajos:
        por_act[a["id"]] = round(esfuerzo[a["id"]] * tarifa, 2)
    # ajuste de redondeo para que el personal sume exactamente 40 000
    dif = round(PERSONAL_TOTAL - sum(por_act.values()), 2)
    mayor = max(por_act, key=por_act.get)
    por_act[mayor] = round(por_act[mayor] + dif, 2)
    otros_por_act = {}
    for edt, _, monto in OTROS:
        destino = next(a["id"] for a in trabajos if a["edt"] == edt)
        otros_por_act[destino] = otros_por_act.get(destino, 0) + monto
    return dict(esfuerzo=esfuerzo, total_dp=total_dp, tarifa=tarifa, personal=por_act, otros=otros_por_act)


def costo_por_mes(act, seg, costos):
    """Distribuye el costo de cada actividad de forma uniforme en sus días laborables (línea base mensual)."""
    meses = {}
    for a in [x for x in act.values() if x["dur"]] + [seg]:
        total = costos["personal"].get(a["id"], 0) + costos["otros"].get(a["id"], 0)
        d, dias = a["inicio"], []
        while d <= a["fin"]:
            if es_laborable(d):
                dias.append(d)
            d += timedelta(days=1)
        for d in dias:
            k = (d.year, d.month)
            meses[k] = meses.get(k, 0) + total / len(dias)
    return dict(sorted(meses.items()))


def soles(x):
    return f"S/ {x:,.2f}"


MESES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def f(d):
    return d.strftime("%d/%m/%Y")


if __name__ == "__main__":
    act, orden, seg, fin = calcular_cronograma()
    for i in orden:
        a = act[i]
        print(f"{i:4} {a['edt']:6} {a['dur']:3}d {f(a['inicio'])} {f(a['fin'])} holg={a['holgura']:3} {'CRÍTICA' if a['critica'] else ''}  {a['nombre'][:55]}")
    print("Seguimiento", f(seg["inicio"]), f(seg["fin"]), seg["dur"], "días")
    print("FIN calculado:", f(fin), " FIN del acta:", f(FIN_ACTA))
    c = calcular_costos(act, seg)
    print("días-persona:", round(c["total_dp"], 1), "tarifa:", round(c["tarifa"], 2))
    print("personal:", round(sum(c["personal"].values()), 2), "otros:", sum(c["otros"].values()))
    for k, v in costo_por_mes(act, seg, c).items():
        print(k, round(v, 2))
