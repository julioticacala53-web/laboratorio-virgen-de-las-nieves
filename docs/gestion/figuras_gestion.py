"""Figuras del informe de gestión: EDT, matriz poder-interés, Gantt, curva S y diagramas BPMN 2.0.

Uso: python3 docs/gestion/figuras_gestion.py   (genera los PNG en docs/gestion/figuras/)
"""
import textwrap
from datetime import date, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

import datos_gestion as D

OUT = Path(__file__).resolve().parent / "figuras"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

AZUL = "#1F3A5F"
GRIS = "#5B6670"
ROJO = "#B3261E"
CLARO = "#EEF2F6"


def guardar(fig, nombre):
    fig.savefig(OUT / f"{nombre}.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("figura", nombre)


# ================================================================== EDT
def figura_edt():
    hijos = {}
    for c, _ in D.EDT:
        if c.count(".") == 1:
            hijos[c] = [x for x, _ in D.EDT if x.startswith(c + ".")]
    n2 = list(hijos)
    fig, ax = plt.subplots(figsize=(17, 10))
    ax.set_xlim(0, len(n2) * 2.45 + 0.2); ax.set_ylim(-1.3, 10.6); ax.axis("off")
    w, h = 2.15, 0.95

    def caja(x, y, codigo, texto, nivel):
        color = {0: AZUL, 1: "#2F5D8A", 2: "white"}[nivel]
        tcolor = "white" if nivel < 2 else "black"
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=color, ec=AZUL, lw=1.3))
        t = "\n".join(textwrap.wrap(texto, 19))
        ax.text(x, y + 0.2, codigo, ha="center", va="center", fontsize=8.5, color=tcolor, fontweight="bold")
        ax.text(x, y - 0.12, t, ha="center", va="center", fontsize=8.2, color=tcolor,
                fontweight="bold" if nivel < 2 else "normal")

    xr = (len(n2) * 2.45 + 0.2) / 2
    caja(xr, 9.9, "1", "Portal Web LabVirgen", 0)
    y2 = 8.0
    ax.plot([xr, xr], [9.9 - h / 2, 8.95], color=AZUL, lw=1.2)
    xs = [1.3 + i * 2.45 for i in range(len(n2))]
    ax.plot([xs[0], xs[-1]], [8.95, 8.95], color=AZUL, lw=1.2)
    for x, c in zip(xs, n2):
        ax.plot([x, x], [8.95, y2 + h / 2], color=AZUL, lw=1.2)
        caja(x, y2, c, D.NOMBRE_EDT[c], 1)
        for k, hcod in enumerate(hijos[c]):
            y = y2 - 1.45 * (k + 1)
            ax.plot([x - w / 2 + 0.12, x - w / 2 + 0.12], [y2 - h / 2, y], color=GRIS, lw=1)
            ax.plot([x - w / 2 + 0.12, x - w / 2 + 0.25], [y, y], color=GRIS, lw=1)
            caja(x + 0.13, y, hcod, D.NOMBRE_EDT[hcod], 2)
    guardar(fig, "edt")


# ================================================================== matriz poder-interés
def figura_poder_interes():
    # (nombre corto, poder 0-10, interés 0-10)
    puntos = [
        ("Director del laboratorio", 8.6, 8.95), ("Responsable del proyecto", 6.9, 8.75),
        ("Protección de datos", 8.6, 7.6), ("Calidad / Normativa", 7.0, 7.2),
        ("SUSALUD / RENIPRESS", 8.8, 3.2), ("Personal técnico y admin.", 3.6, 8.6),
        ("Médicos especialistas", 3.2, 7.4), ("Pacientes", 2.2, 8.95),
        ("Proveedor de hosting", 3.9, 6.5), ("Visitantes sin cuenta", 1.6, 2.4),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    cuad = [((0, 5), "MANTENER INFORMADOS", "#E8F1FA"), ((5, 5), "GESTIONAR DE CERCA", "#F9E3E1"),
            ((0, 0), "MONITOREAR", "#F2F2F2"), ((5, 0), "MANTENER SATISFECHOS", "#FFF4DC")]
    for (x, y), t, c in cuad:
        ax.add_patch(Rectangle((x, y), 5, 5, fc=c, ec="white"))
        ax.text(x + 2.5, y + 4.6, t, ha="center", fontsize=11, fontweight="bold", color=GRIS)
    for n, p, i in puntos:
        ax.add_patch(Circle((p, i), 0.17, fc=AZUL, ec="white", lw=1.5, zorder=3))
        ax.text(p, i - 0.42, n, ha="center", va="top", fontsize=9, zorder=4)
    ax.axhline(5, color="white", lw=3); ax.axvline(5, color="white", lw=3)
    ax.set_xlabel("PODER (capacidad de influir en el proyecto) →", fontsize=10.5)
    ax.set_ylabel("INTERÉS (cuánto le afecta el proyecto) →", fontsize=10.5)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#999")
    guardar(fig, "poder_interes")


# ================================================================== Gantt
def figura_gantt():
    act, orden, seg, fin = D.calcular_cronograma()
    filas = [seg] + [act[i] for i in orden]
    fig, ax = plt.subplots(figsize=(17, 11))
    for k, a in enumerate(filas):
        y = len(filas) - k
        if a["dur"] == 0:
            ax.scatter([mdates.date2num(a["fin"]) + 0.5], [y], marker="D", s=90, color="black", zorder=3)
            ax.text(mdates.date2num(a["fin"]) + 2.5, y, f"{a['nombre'].replace('Hito: ', '')}  ({D.f(a['fin'])})",
                    va="center", fontsize=8.5, fontweight="bold")
        else:
            ini = mdates.date2num(a["inicio"]); dur = (a["fin"] - a["inicio"]).days + 1
            color = ROJO if a["critica"] else ("#8FA9C4" if a["id"] == "A00" else AZUL)
            ax.barh(y, dur, left=ini, height=0.62, color=color, edgecolor="white")
        etiqueta = f"{a['id']}  {a['nombre']}"
        ax.text(mdates.date2num(D.INICIO) - 2, y, etiqueta[:70], ha="right", va="center", fontsize=8.6,
                fontweight="bold" if a["dur"] == 0 else "normal")
    ax.set_ylim(0.3, len(filas) + 0.8)
    ax.set_xlim(mdates.date2num(D.INICIO) - 1, mdates.date2num(D.FIN_ACTA) + 16)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, _: f"{D.MESES[mdates.num2date(v).month].capitalize()} {mdates.num2date(v).year}"))
    ax.xaxis.set_minor_locator(mdates.WeekdayLocator(byweekday=0))
    ax.grid(axis="x", which="major", color="#bbb", lw=0.8); ax.grid(axis="x", which="minor", color="#eee", lw=0.5)
    ax.set_yticks([]); ax.xaxis.tick_top()
    for s in ("left", "right", "bottom"):
        ax.spines[s].set_visible(False)
    # fases del acta
    fases = [("Inicio", date(2026, 10, 5), date(2026, 10, 9)), ("Análisis y diseño", date(2026, 10, 12), date(2026, 11, 19)),
             ("Desarrollo", date(2026, 11, 20), date(2027, 2, 2)), ("Pruebas", date(2027, 2, 3), date(2027, 2, 19)),
             ("Implementación", date(2027, 2, 22), date(2027, 3, 4)), ("Cierre", date(2027, 3, 5), date(2027, 3, 12))]
    for i, (n, a, b) in enumerate(fases):
        ax.axvspan(mdates.date2num(a), mdates.date2num(b) + 1, ymin=0, ymax=1, color=["#F4F6F8", "white"][i % 2], zorder=0)
        ax.text(mdates.date2num(a) + ((b - a).days + 1) / 2, 0.55 - 0.45 * (n == "Cierre"), n, ha="center", fontsize=8.5,
                color=GRIS, style="italic")
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    ax.legend(handles=[Patch(color=ROJO, label="Actividad de la ruta crítica (holgura 0)"),
                       Patch(color=AZUL, label="Actividad con holgura"),
                       Patch(color="#8FA9C4", label="Esfuerzo de nivel (seguimiento y control)"),
                       Line2D([], [], marker="D", color="black", ls="", label="Hito")],
              loc="lower left", bbox_to_anchor=(0.0, -0.08), ncol=4, frameon=False, fontsize=9)
    guardar(fig, "gantt")


# ================================================================== curva S
def figura_curva_s():
    act, orden, seg, fin = D.calcular_cronograma()
    c = D.calcular_costos(act, seg)
    meses = D.costo_por_mes(act, seg, c)
    etiquetas = [f"{D.MESES[m][:3].capitalize()} {a}" for a, m in meses]
    valores = list(meses.values())
    acum, s = [], 0
    for v in valores:
        s += v; acum.append(s)
    fig, ax = plt.subplots(figsize=(11, 5.8))
    ax.bar(etiquetas, valores, color="#8FA9C4", label="Costo planificado del mes")
    ax.plot(etiquetas, acum, color=AZUL, marker="o", lw=2.4, label="Costo acumulado (curva S)")
    for x, y in zip(etiquetas, acum):
        ax.text(x, y + 1500, D.soles(y), ha="right", fontsize=8.6, color=AZUL, bbox=dict(fc="white", ec="none", pad=0.5))
    ax.axhline(46000, color=GRIS, ls="--", lw=1.2); ax.text(-0.45, 46600, "Costos directos: S/ 46,000.00", fontsize=8.8, color=GRIS)
    ax.axhline(D.PRESUPUESTO, color=ROJO, ls="--", lw=1.4)
    ax.text(-0.45, D.PRESUPUESTO + 600, "Presupuesto con reserva de contingencia: S/ 50,600.00", fontsize=8.8, color=ROJO)
    ax.set_ylim(0, 56000); ax.set_ylabel("Soles (S/)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(axis="y", color="#eee"); ax.legend(loc="center left", frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    guardar(fig, "curva_s")


# ================================================================== BPMN 2.0
class Bpmn:
    """Dibujo de diagramas BPMN 2.0 (pools, carriles, eventos, tareas, compuertas, flujos y anotaciones)."""

    def __init__(self, ancho, alto, escala=0.52):
        self.fig, self.ax = plt.subplots(figsize=(ancho * escala, alto * escala))
        self.ax.set_xlim(0, ancho); self.ax.set_ylim(0, alto); self.ax.axis("off")
        self.ax.set_aspect("equal")
        self.w, self.h = 2.7, 1.5

    # ---- contenedores
    def pool(self, y0, y1, x1, nombre, carriles=None, caja_negra=False):
        ax = self.ax
        ax.add_patch(Rectangle((0.2, y0), x1 - 0.2, y1 - y0, fc="white", ec="black", lw=1.6, zorder=0))
        ax.add_patch(Rectangle((0.2, y0), 0.8, y1 - y0, fc=CLARO, ec="black", lw=1.6, zorder=0))
        ax.text(0.6, (y0 + y1) / 2, nombre, rotation=90, ha="center", va="center", fontsize=10.5, fontweight="bold")
        if carriles:
            for (a, b, n) in carriles:
                ax.add_patch(Rectangle((1.0, a), 0.9, b - a, fc="#F7F9FB", ec="black", lw=1, zorder=0))
                ax.text(1.45, (a + b) / 2, "\n".join(textwrap.wrap(n, 26)), rotation=90, ha="center", va="center", fontsize=8.0)
                ax.plot([1.0, x1], [a, a], color="black", lw=1, zorder=0)
        if caja_negra:
            ax.text((1.0 + x1) / 2, (y0 + y1) / 2, "(participante externo – caja negra)", ha="center", va="center",
                    fontsize=8.5, color=GRIS, style="italic")

    # ---- nodos
    def tarea(self, x, y, texto, tipo=None):
        w, h = self.w, self.h
        self.ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.18",
                                         fc="white", ec="black", lw=1.3, zorder=2))
        self.ax.text(x, y - 0.1, "\n".join(textwrap.wrap(texto, 17)), ha="center", va="center", fontsize=6.9, zorder=3,
                     linespacing=1.15)
        ix, iy = x - w / 2 + 0.22, y + h / 2 - 0.2
        if tipo == "usuario":
            self.ax.add_patch(Circle((ix, iy + 0.04), 0.06, fc="white", ec="black", lw=0.8, zorder=3))
            self.ax.add_patch(FancyBboxPatch((ix - 0.11, iy - 0.13), 0.22, 0.1, boxstyle="round,pad=0,rounding_size=0.05",
                                             fc="white", ec="black", lw=0.8, zorder=3))
        elif tipo == "servicio":
            self.ax.text(ix, iy - 0.02, "⚙", ha="center", va="center", fontsize=9, zorder=3)
        elif tipo in ("envio", "recepcion"):
            self._sobre(ix, iy, 0.26, 0.17, relleno=tipo == "envio")
        elif tipo == "manual":
            self.ax.add_patch(FancyBboxPatch((ix - 0.11, iy - 0.11), 0.2, 0.17, boxstyle="round,pad=0,rounding_size=0.04",
                                             fc="white", ec="black", lw=0.8, zorder=3))
            for k in range(3):
                self.ax.plot([ix - 0.06 + k * 0.06] * 2, [iy + 0.06, iy + 0.15], color="black", lw=0.8, zorder=3)
        return (x, y)

    def _sobre(self, x, y, w, h, relleno):
        fc, lc = ("black", "white") if relleno else ("white", "black")
        self.ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec="black", lw=0.8, zorder=4))
        self.ax.plot([x - w / 2, x, x + w / 2], [y + h / 2, y, y + h / 2], color=lc, lw=0.8, zorder=5)

    def evento(self, x, y, tipo="inicio", mensaje=False, texto="", envio=False, temporizador=False, discontinuo=False):
        r = 0.38
        lw = {"inicio": 1.3, "fin": 3.6, "intermedio": 1.2}[tipo]
        ls = (0, (3, 2)) if discontinuo else "-"
        self.ax.add_patch(Circle((x, y), r, fc="white", ec="black", lw=lw, ls=ls, zorder=4))
        if tipo == "intermedio":
            self.ax.add_patch(Circle((x, y), r - 0.07, fc="none", ec="black", lw=1.0, ls=ls, zorder=4))
        if mensaje:
            self._sobre(x, y, 0.34, 0.22, relleno=envio or tipo == "fin")
        if temporizador:
            self.ax.add_patch(Circle((x, y), 0.2, fc="white", ec="black", lw=0.9, zorder=5))
            self.ax.plot([x, x], [y, y + 0.15], color="black", lw=0.9, zorder=6)
            self.ax.plot([x, x + 0.1], [y, y], color="black", lw=0.9, zorder=6)
        if texto:
            self.ax.text(x, y - r - 0.12, "\n".join(textwrap.wrap(texto, 18)), ha="center", va="top", fontsize=7.3, zorder=3)
        return (x, y)

    def compuerta(self, x, y, texto="", abajo=False):
        r = 0.5
        self.ax.add_patch(Polygon([(x, y + r), (x + r, y), (x, y - r), (x - r, y)], closed=True, fc="white", ec="black",
                                  lw=1.3, zorder=2))
        self.ax.text(x, y, "✕", ha="center", va="center", fontsize=11, fontweight="bold", zorder=3)
        if texto:
            yy, va = (y - r - 0.12, "top") if abajo else (y + r + 0.12, "bottom")
            self.ax.text(x, yy, texto, ha="center", va=va, fontsize=7.6, zorder=3, fontweight="bold")
        return (x, y)

    # ---- conectores
    def secuencia(self, puntos, etiqueta=None, pos=0):
        xs, ys = zip(*puntos)
        self.ax.plot(xs[:-1] + (xs[-1],), ys, color="black", lw=1.15, zorder=1, solid_capstyle="butt")
        a, b = puntos[-2], puntos[-1]
        self.ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color="black", lw=1.15, zorder=1))
        if etiqueta:
            px, py = puntos[pos]
            self.ax.text(px + 0.12, py + 0.12, etiqueta, fontsize=7.6, fontweight="bold", zorder=4)

    def mensaje(self, puntos, etiqueta=None, lado="derecha", etq=None):
        xs, ys = zip(*puntos)
        self.ax.plot(xs, ys, color="black", lw=1.0, ls=(0, (4, 3)), zorder=1)
        self.ax.add_patch(Circle(puntos[0], 0.09, fc="white", ec="black", lw=0.9, zorder=3))
        a, b = puntos[-2], puntos[-1]
        self.ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=12, fc="white", ec="black", lw=1.0,
                                          ls=(0, (4, 3)), zorder=1))
        if etiqueta:
            mx, my = etq if etq else ((puntos[0][0] + puntos[-1][0]) / 2, (puntos[0][1] + puntos[-1][1]) / 2)
            dx = 0.14 if lado == "derecha" else -0.14
            self.ax.text(mx + dx, my, "\n".join(textwrap.wrap(etiqueta, 18)), fontsize=7.1, style="italic",
                         ha="left" if lado == "derecha" else "right", va="center", zorder=4,
                         bbox=dict(fc="white", ec="none", pad=0.6))

    def anotacion(self, x, y, texto, desde=None, color="black"):
        lineas = textwrap.wrap(texto, 24)
        alto = 0.3 * len(lineas) + 0.15
        self.ax.plot([x + 0.15, x, x, x + 0.15], [y + alto / 2, y + alto / 2, y - alto / 2, y - alto / 2], color=color, lw=1, zorder=2)
        self.ax.text(x + 0.12, y, "\n".join(lineas), fontsize=7, va="center", color=color, zorder=3,
                     bbox=dict(fc="white", ec="none", pad=0.3))
        if desde:
            self.ax.plot([desde[0], x], [desde[1], y], color=GRIS, lw=0.8, ls=":", zorder=1)


def figura_bpmn_tobe():
    W, H = 42.5, 23.2
    b = Bpmn(W, H, escala=0.46)
    b.pool(20.4, 22.9, W - 0.2, "Paciente", caja_negra=True)
    carr = [(13.4, 18.2, "Sistema LabVirgen (microservicios)"), (8.8, 13.4, "Recepción y caja (personal admin.)"),
            (4.4, 8.8, "Tecnólogo médico (personal técnico)"), (0.0, 4.4, "Profesional validador")]
    b.pool(0.0, 18.2, W - 0.2, "Laboratorio Clínico Virgen de las Nieves", carriles=carr)
    yS, yR, yT, yV = 15.4, 11.6, 6.3, 2.1
    w2, h2 = b.w / 2, b.h / 2
    gap = 19.3   # franja libre entre pools: ahí van las etiquetas de los mensajes
    # --- Sistema
    b.evento(3.0, yS, "inicio", mensaje=True, texto="Solicitud de cita recibida")
    b.tarea(6.2, yS, "Registrar la cita y generar la orden VN-…", "servicio")
    b.tarea(9.6, yS, "Enviar indicaciones de pago y preparación", "envio")
    b.secuencia([(3.38, yS), (6.2 - w2, yS)])
    b.secuencia([(6.2 + w2, yS), (9.6 - w2, yS)])
    # --- Recepción y caja
    b.evento(12.6, yR, "intermedio", mensaje=True, texto="Comprobante de pago recibido")
    b.secuencia([(9.6 + w2, yS), (11.3, yS), (11.3, yR), (12.22, yR)])
    b.tarea(15.6, yR, "Verificar el pago (Yape, Plin, transferencia o sede)", "usuario")
    b.secuencia([(12.98, yR), (15.6 - w2, yR)])
    b.compuerta(18.6, yR, "¿Pago válido?")
    b.secuencia([(15.6 + w2, yR), (18.1, yR)])
    yo = 9.75
    b.tarea(18.6, yo, "Observar el pago", "envio")
    b.secuencia([(18.6, yR - 0.5), (18.6, yo + h2)], "No", pos=0)
    b.secuencia([(18.6, yo - h2), (18.6, 8.95), (12.6, 8.95), (12.6, yR - 0.38)])
    b.tarea(21.8, yR, "Confirmar el pago", "usuario")
    b.secuencia([(19.1, yR), (21.8 - w2, yR)], "Sí", pos=0)
    # --- Tecnólogo médico
    b.tarea(21.8, yT, "Recibir al paciente y tomar la muestra (código único)", "usuario")
    b.secuencia([(21.8, yR - h2), (21.8, yT + h2)])
    b.tarea(25.4, yT, "Procesar la muestra en el analizador", "manual")
    b.tarea(29.0, yT, "Registrar los resultados", "usuario")
    b.secuencia([(21.8 + w2, yT), (25.4 - w2, yT)])
    b.secuencia([(25.4 + w2, yT), (29.0 - w2, yT)])
    # --- Profesional validador
    b.tarea(29.0, yV, "Revisar los resultados", "usuario")
    b.secuencia([(29.0, yT - h2), (29.0, yV + h2)])
    b.compuerta(32.2, yV, "¿Resultados conformes?", abajo=True)
    b.secuencia([(29.0 + w2, yV), (31.7, yV)])
    b.secuencia([(32.2, yV + 0.5), (32.2, yT), (29.0 + w2, yT)], "No: devolver para corrección", pos=1)
    b.tarea(35.4, yV, "Validar y firmar el informe", "usuario")
    b.secuencia([(32.7, yV), (35.4 - w2, yV)], "Sí", pos=0)
    # --- Sistema (cierre)
    b.tarea(35.4, yS, "Generar el informe PDF con código QR", "servicio")
    b.secuencia([(35.4, yV + h2), (35.4, yS - h2)])
    b.tarea(38.8, yS, "Notificar al paciente por correo", "envio")
    b.secuencia([(35.4 + w2, yS), (38.8 - w2, yS)])
    b.evento(41.3, yS, "fin", texto="Resultado publicado")
    b.secuencia([(38.8 + w2, yS), (40.92, yS)])
    # --- mensajes con el paciente
    b.mensaje([(3.0, 20.4), (3.0, yS + 0.38)], "Reserva la cita en el portal", etq=(3.0, gap))
    b.mensaje([(9.6, yS + h2), (9.6, 20.4)], "Orden e indicaciones", etq=(9.6, gap))
    b.mensaje([(12.6, 20.4), (12.6, yR + 0.38)], "Envía el comprobante", etq=(12.6, gap))
    b.mensaje([(18.6 - w2, yo + 0.2), (17.05, yo + 0.2), (17.05, 20.4)], "Pago observado", etq=(17.05, gap - 0.5))
    b.mensaje([(23.35, 20.4), (23.35, yT + 0.35), (21.8 + w2, yT + 0.35)], "Acude a la sede con su orden", etq=(23.35, gap))
    b.mensaje([(38.8, yS + h2), (38.8, 20.4)], "Aviso: resultado listo", etq=(38.8, gap))
    # --- anotaciones: estados reales de la cita en el sistema (trazabilidad, RF-04)
    b.anotacion(4.6, yS + 1.75, "Estado: Reservada", desde=(6.2, yS + h2))
    b.anotacion(19.4, yT - 1.65, "Estado: Muestra recibida", desde=(21.8, yT - h2))
    b.anotacion(23.6, yT - 1.65, "Estado: En análisis", desde=(25.4, yT - h2))
    b.anotacion(22.6, yV, "Estado: En validación. Quien registró no puede validar.", desde=(29.0 - w2, yV))
    b.anotacion(31.0, yS + 1.75, "Estado: Resultado publicado (registro inmutable en auditoría)", desde=(35.4, yS + h2))
    guardar(b.fig, "bpmn_tobe")


def figura_bpmn_asis():
    W, H = 34.5, 18.6
    b = Bpmn(W, H, escala=0.46)
    b.pool(15.8, 18.3, W - 0.2, "Paciente", caja_negra=True)
    carr = [(9.0, 13.6, "Recepción y caja"), (4.5, 9.0, "Tecnólogo médico"), (0.0, 4.5, "Profesional validador")]
    b.pool(0.0, 13.6, W - 0.2, "Laboratorio (proceso actual, sin portal)", carriles=carr)
    yR, yT, yV = 11.0, 6.5, 2.2
    w2, h2 = b.w / 2, b.h / 2
    gap = 14.7
    b.evento(3.0, yR, "inicio", mensaje=True, texto="Paciente llega a la sede")
    b.tarea(6.2, yR, "Atender en ventanilla y anotar en el cuaderno", "manual")
    b.secuencia([(3.38, yR), (6.2 - w2, yR)])
    b.tarea(9.6, yR, "Cobrar en efectivo y entregar la boleta", "manual")
    b.secuencia([(6.2 + w2, yR), (9.6 - w2, yR)])
    b.tarea(13.0, yT, "Tomar la muestra y rotularla a mano", "manual")
    b.secuencia([(9.6 + w2, yR), (13.0, yR), (13.0, yT + h2)])
    b.tarea(16.4, yT, "Procesar la muestra en el analizador", "manual")
    b.secuencia([(13.0 + w2, yT), (16.4 - w2, yT)])
    b.tarea(19.8, yT, "Transcribir los resultados en un formato físico", "manual")
    b.secuencia([(16.4 + w2, yT), (19.8 - w2, yT)])
    b.tarea(19.8, yV, "Revisar y firmar el informe impreso", "manual")
    b.secuencia([(19.8, yT - h2), (19.8, yV + h2)])
    b.tarea(23.2, yR, "Guardar el informe en el archivo físico", "manual")
    b.secuencia([(19.8 + w2, yV), (23.2, yV), (23.2, yR - h2)])
    b.evento(26.2, yR, "intermedio", mensaje=True, texto="Paciente regresa a recoger")
    b.secuencia([(23.2 + w2, yR), (25.82, yR)])
    b.tarea(29.2, yR, "Buscar y entregar el informe impreso", "manual")
    b.secuencia([(26.58, yR), (29.2 - w2, yR)])
    b.evento(32.6, yR, "fin", texto="Informe entregado")
    b.secuencia([(29.2 + w2, yR), (32.22, yR)])
    b.mensaje([(3.0, 15.8), (3.0, yR + 0.38)], "Acude sin cita", etq=(3.0, gap))
    b.mensaje([(26.2, 15.8), (26.2, yR + 0.38)], "Vuelve otro día", etq=(26.2, gap))
    b.mensaje([(29.2, yR + h2), (29.2, 15.8)], "Informe en papel", etq=(29.2, gap))
    r = ROJO
    b.anotacion(4.4, yR + 1.75, "Colas y espera; datos en un cuaderno", desde=(6.2, yR + h2), color=r)
    b.anotacion(9.4, yT - 1.6, "Rotulado a mano: riesgo de confundir muestras", desde=(13.0 - w2, yT - 0.3), color=r)
    b.anotacion(21.4, yT + 1.75, "Errores de transcripción; sin trazabilidad", desde=(19.8 + w2, yT + 0.3), color=r)
    b.anotacion(23.6, yR + 1.75, "El paciente debe volver a la sede", desde=(26.2, yR + 0.38), color=r)
    guardar(b.fig, "bpmn_asis")


def figura_bpmn_caso6():
    """Caso práctico 6 de la Guía BPMN: evaluación de hipotecas (Mortgage Co.)."""
    W, H = 28.6, 15.3
    b = Bpmn(W, H, escala=0.6)
    b.pool(12.8, 15.0, W - 0.2, "Cliente", caja_negra=True)
    b.pool(0.0, 11.0, W - 0.2, "Mortgage Co.", carriles=[(4.8, 11.0, "Atención al cliente"), (0.0, 4.8, "Evaluación de riesgos")])
    yA, yR, yE = 8.8, 6.6, 2.4
    w2, h2 = b.w / 2, b.h / 2
    gap = 11.9
    b.evento(3.0, yA, "inicio", mensaje=True, texto="Pedido recibido")
    b.tarea(6.2, yA, "Enviar formulario", "envio")
    b.secuencia([(3.38, yA), (6.2 - w2, yA)])
    b.tarea(10.0, yA, "Esperar formulario", "recepcion")
    b.secuencia([(6.2 + w2, yA), (10.0 - w2, yA)])
    # temporizador adjunto NO interrumpible (borde discontinuo) en el borde inferior de la tarea
    b.evento(10.0, yA - h2, "intermedio", temporizador=True, discontinuo=True)
    b.ax.text(10.5, yA - h2 - 0.35, "7 días", fontsize=7.6, fontweight="bold", va="top")
    b.tarea(10.0, yR - 0.4, "Enviar recordatorio", "envio")
    b.secuencia([(10.0, yA - h2 - 0.38), (10.0, yR - 0.4 + h2)])
    b.evento(13.2, yR - 0.4, "fin", mensaje=True, texto="Recordatorio enviado")
    b.secuencia([(10.0 + w2, yR - 0.4), (12.82, yR - 0.4)])
    # evaluación
    b.tarea(15.4, yE, "Realizar evaluación de riesgo", "usuario")
    b.secuencia([(10.0 + w2, yA), (15.4, yA), (15.4, yE + h2)])
    b.compuerta(18.8, yE, "¿Hipoteca aprobada?")
    b.secuencia([(15.4 + w2, yE), (18.3, yE)])
    b.tarea(21.0, yA, "Ofrecer hipoteca", "envio")
    b.secuencia([(18.8, yE + 0.5), (18.8, yA), (21.0 - w2, yA)], "Sí", pos=1)
    b.tarea(24.6, yE, "Enviar rechazo", "envio")
    b.secuencia([(19.3, yE), (24.6 - w2, yE)], "No", pos=0)
    b.ax.plot([19.55, 19.75], [yE - 0.14, yE + 0.14], color="black", lw=1.3, zorder=3)   # marca de flujo predeterminado
    b.evento(23.4, yA, "fin", texto="Hipoteca aprobada")
    b.secuencia([(21.0 + w2, yA), (23.02, yA)])
    b.evento(27.4, yE, "fin", texto="Solicitud rechazada")
    b.secuencia([(24.6 + w2, yE), (27.02, yE)])
    # mensajes con el cliente
    b.mensaje([(3.0, 12.8), (3.0, yA + 0.38)], "Solicitud de información", etq=(3.0, gap))
    b.mensaje([(6.2, yA + h2), (6.2, 12.8)], "Formularios oficiales", etq=(6.2, gap))
    b.mensaje([(10.0, 12.8), (10.0, yA + h2)], "Formulario diligenciado", etq=(10.0, gap))
    b.mensaje([(13.2, yR - 0.4 + 0.38), (13.2, 12.8)], "Recordatorio por correo", etq=(13.2, gap))
    b.mensaje([(21.0, yA + h2), (21.0, 12.8)], "Oferta de hipoteca", etq=(21.0, gap))
    b.mensaje([(24.6, yE + h2), (24.6, 12.8)], "Carta de rechazo", etq=(24.6, gap))
    b.anotacion(4.6, yR - 0.4, "Temporizador NO interrumpible: recuerda sin cancelar la espera", desde=(9.62, yA - h2))
    b.anotacion(15.9, yE - 1.6, "«No» es el flujo predeterminado", desde=(19.65, yE - 0.1))
    guardar(b.fig, "bpmn_caso6")


if __name__ == "__main__":
    figura_edt()
    figura_poder_interes()
    figura_gantt()
    figura_curva_s()
    figura_bpmn_asis()
    figura_bpmn_tobe()
    figura_bpmn_caso6()
