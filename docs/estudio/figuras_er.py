#!/usr/bin/env python3
"""Diagramas de tablas (estilo MySQL Workbench) de las 6 bases de datos de LabVirgen.

Los tipos de cada columna salen de columnas_reales.tsv, que se sacó de las bases reales
(information_schema de PostgreSQL y MySQL). Uso:  python3 docs/estudio/figuras_er.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle, Circle   # noqa: E402

E = Path(__file__).resolve().parent
FIG = E / "figuras"

# ----------------------------------------------------------------- colores (estilo Workbench)
CAB = "#8FB4D4"; CAB_BORDE = "#5E86AA"; FONDO = "#FFFFFF"; PIE = "#D9D9D9"
PK = "#E8B923"; FK = "#D9534F"; CAMPO = "#5BC0DE"; EXT = "#8E5BB5"
LINEA = "#3A3A3A"; GRIS = "#6B6B6B"
GRUPO = {"PostgreSQL": ("#EAF2FB", "#2F6EA8"), "MySQL": ("#FDF1E4", "#C46A12")}

# ----------------------------------------------------------------- datos reales
TIPOS = {}
for bd, tabla, col, tipo, nulo in csv.reader(open(E / "columnas_reales.tsv"), delimiter="\t"):
    tipo = tipo.replace("TIMESTAMP", "TIMESTAMP").replace("DATETIME(6)", "DATETIME")
    if tipo.startswith("ENUM("):
        tipo = "ENUM(…)"
    TIPOS[(tabla, col)] = (tipo, nulo == "YES")

# tipo de cada columna: P = clave primaria, F = clave foránea (misma base), X = id de otro servicio, U = único
TABLAS = {
    "usuario": ("ms_usuario", [("id", "P"), ("email", "U"), ("password", ""), ("nombres", ""), ("apellidos", ""),
                               ("dni", "U"), ("celular", ""), ("fecha_nacimiento", ""), ("sexo", ""), ("rol", ""),
                               ("cmp", ""), ("rne", ""), ("especialidad", ""), ("cargo", ""), ("colegiatura", ""),
                               ("email_verificado", ""), ("activo", ""), ("intentos_fallidos", ""),
                               ("bloqueado_hasta", ""), ("version_sesion", ""), ("acepto_terminos_en", ""),
                               ("ultimo_acceso", ""), ("creado_en", "")]),
    "token_cuenta": ("ms_usuario", [("id", "P"), ("usuario_id", "F"), ("tipo", ""), ("hash", "U"),
                                    ("expira_en", ""), ("usado_en", ""), ("creado_en", "")]),
    "analisis": ("ms_analisis", [("id", "P"), ("codigo", "U"), ("nombre", ""), ("categoria", ""), ("precio", ""),
                                 ("entrega", ""), ("preparacion", ""), ("ayuno_horas", ""), ("requiere_orden", ""),
                                 ("activo", "")]),
    "analisis_parametro": ("ms_analisis", [("id", "P"), ("analisis_id", "F"), ("orden", ""), ("nombre", ""),
                                           ("unidad", ""), ("ref_min", ""), ("ref_max", "")]),
    "cita": ("ms_cita", [("id", "P"), ("codigo", "U"), ("codigo_muestra", "U"), ("paciente_id", "X"),
                         ("paciente_nombres", ""), ("paciente_apellidos", ""), ("paciente_dni", ""),
                         ("paciente_email", ""), ("paciente_celular", ""), ("paciente_nacimiento", ""),
                         ("paciente_sexo", ""), ("medico_id", "X"), ("medico_nombre", ""), ("medico_email", ""),
                         ("medico_cmp", ""), ("medico_solicitante", ""), ("fecha_hora", ""), ("modalidad", ""),
                         ("direccion", ""), ("tiene_orden", ""), ("estado", ""), ("total", ""), ("creada_en", "")]),
    "cita_evento": ("ms_cita", [("id", "P"), ("cita_id", "F"), ("estado", ""), ("usuario_id", "X"),
                                ("usuario_nombre", ""), ("nota", ""), ("fecha", "")]),
    "cita_analisis": ("ms_cita", [("cita_id", "F"), ("analisis_id", "X")]),
    "pago": ("ms_pago", [("id", "P"), ("cita_id", "X"), ("metodo", ""), ("monto", ""), ("estado", ""),
                         ("operacion", "U"), ("celular_pagador", ""), ("banco_origen", ""), ("comprobante_tipo", ""),
                         ("reportado_en", ""), ("revisado_por", ""), ("revisado_en", ""), ("motivo_rechazo", "")]),
    "comprobante": ("ms_pago", [("pago_id", "P"), ("imagen", "")]),
    "configuracion": ("ms_pago", [("clave", "P"), ("texto", ""), ("binario", "")]),
    "resultado": ("ms_resultado", [("id", "P"), ("cita_id", "X"), ("paciente_id", "X"), ("cita_fecha_hora", ""),
                                   ("registrado_por_id", "X"), ("registrado_por", ""), ("registrado_en", ""),
                                   ("validado_por_id", "X"), ("validado_por", ""), ("validado_cargo", ""),
                                   ("validado_en", ""), ("codigo_verificacion", "U"), ("observacion", "")]),
    "resultado_item": ("ms_resultado", [("id", "P"), ("resultado_id", "F"), ("orden", ""), ("prueba", ""),
                                        ("valor", ""), ("unidad", ""), ("ref_min", ""), ("ref_max", "")]),
    "auditoria": ("ms_auditoria", [("id", "P"), ("fecha", ""), ("usuario_id", "X"), ("usuario_email", ""),
                                   ("accion", ""), ("detalle", ""), ("ip", ""), ("hash_anterior", ""), ("hash", "")]),
}
MOTOR = {"ms_usuario": "PostgreSQL", "ms_cita": "PostgreSQL", "ms_resultado": "PostgreSQL",
         "ms_auditoria": "PostgreSQL", "ms_analisis": "MySQL", "ms_pago": "MySQL"}
SERVICIO = {"ms_usuario": "ms-usuario-service", "ms_analisis": "ms-analisis-service", "ms_cita": "ms-cita-service",
            "ms_pago": "ms-pago-service", "ms_resultado": "ms-resultado-service", "ms_auditoria": "ms-auditoria-service"}

W = 16.0      # ancho de una tabla
HC = 1.8      # alto de la cabecera
HF = 1.25     # alto de cada fila
HP = 0.7      # pie gris ("Indexes")
PU = 25.0     # puntos de letra por unidad del dibujo (lo fija lienzo())


def F(k):
    """Tamaño de letra proporcional a la unidad del dibujo: así se lee igual en todas las figuras."""
    return k * PU


class Tabla:
    def __init__(self, ax, nombre, x, y, columnas=None, ancho=W, fuente=None, tipos=True):
        self.ax, self.nombre, self.x, self.y, self.w = ax, nombre, x, y, ancho
        self.tipos = tipos
        cols = TABLAS[nombre][1]
        if columnas is not None:
            cols = [c for c in cols if c[0] in columnas] + ([("…", "")] if len(columnas) < len(cols) else [])
            if cols[-1][0] == "…":
                cols[-1] = (f"… y {len(TABLAS[nombre][1]) - len(cols) + 1} campos más", "")
        self.cols = cols
        self.h = HC + HF * len(cols) + HP
        self.fila = {}
        self._dibujar(F(.62) if fuente is None else fuente)

    def _dibujar(self, fs):
        ax, x, y, w = self.ax, self.x, self.y, self.w
        ax.add_patch(Rectangle((x + .25, y - self.h - .25), w, self.h, fc="#00000022", ec="none", zorder=2))
        ax.add_patch(Rectangle((x, y - self.h), w, self.h, fc=FONDO, ec=CAB_BORDE, lw=1.0, zorder=3))
        ax.add_patch(Rectangle((x, y - HC), w, HC, fc=CAB, ec=CAB_BORDE, lw=1.0, zorder=4))
        ax.add_patch(Rectangle((x + .35, y - HC + .5), .75, .8, fc="white", ec=CAB_BORDE, lw=.6, zorder=5))
        for k in range(3):
            ax.plot([x + .45, x + 1.0], [y - HC + .7 + k * .2] * 2, color=CAB_BORDE, lw=.4, zorder=6)
        ax.text(x + 1.45, y - HC / 2, self.nombre, fontsize=fs * 1.18, fontweight="bold", va="center",
                color="#1F2D3D", zorder=6)
        if len(self.nombre) * fs * 1.18 * .62 / PU + 2.6 < w:
            ax.add_patch(Polygon([[x + w - 1.2, y - .65], [x + w - .4, y - .65], [x + w - .8, y - 1.15]],
                                 fc="#41566E", ec="none", zorder=6))
        for i, (col, tipo) in enumerate(self.cols):
            cy = y - HC - HF * (i + .5)
            self.fila[col] = cy
            if col.startswith("…"):
                ax.text(x + 1.45, cy, col, fontsize=fs * .92, va="center", style="italic", color=GRIS, zorder=6)
                continue
            t, nulo = TIPOS[(self.nombre, col)]
            self._icono(x + .75, cy, tipo, nulo)
            ax.text(x + 1.45, cy, f"{col} {t}" if self.tipos else col, fontsize=fs, va="center", color="#1F1F1F", zorder=6,
                    fontweight="bold" if tipo == "P" else "normal")
        ax.add_patch(Rectangle((x, y - self.h), w, HP, fc=PIE, ec=CAB_BORDE, lw=.6, zorder=4))
        ax.text(x + .4, y - self.h + HP / 2, "Indexes", fontsize=fs * .7, va="center", color="#555", zorder=6)

    def _icono(self, cx, cy, tipo, nulo):
        ax = self.ax
        if tipo == "P":      # llave dorada
            ax.add_patch(Circle((cx - .15, cy), .22, fc=PK, ec="#9A7A10", lw=.5, zorder=7))
            ax.add_patch(Rectangle((cx - .02, cy - .06), .38, .12, fc=PK, ec="#9A7A10", lw=.4, zorder=7))
            ax.add_patch(Rectangle((cx + .26, cy - .18), .08, .12, fc=PK, ec="#9A7A10", lw=.3, zorder=7))
            return
        color = {"F": FK, "X": EXT}.get(tipo, CAMPO)
        lleno = not nulo or tipo in ("F",)
        d = .26
        ax.add_patch(Polygon([[cx, cy + d], [cx + d, cy], [cx, cy - d], [cx - d, cy]],
                             fc=color if lleno else "white", ec=color, lw=1.0, zorder=7))

    # puntos de anclaje
    def izq(self, col): return (self.x, self.fila[col])
    def der(self, col): return (self.x + self.w, self.fila[col])
    def arriba(self): return (self.x + self.w / 2, self.y)
    def abajo(self): return (self.x + self.w / 2, self.y - self.h)


# ----------------------------------------------------------------- relaciones (pata de gallo)
def _marca(ax, p, direccion, tipo, color):
    """Dibuja la terminación de la línea en el punto p. direccion = vector unitario que sale de la tabla."""
    (x, y), (dx, dy) = p, direccion
    nx, ny = -dy, dx
    if tipo == "muchos":
        base = (x + dx * 1.1, y + dy * 1.1)
        for s in (-1, 0, 1):
            ax.plot([base[0], x + nx * .5 * s], [base[1], y + ny * .5 * s], color=color, lw=1.0, zorder=8)
        bx, by = x + dx * 1.4, y + dy * 1.4
        ax.plot([bx + nx * .45, bx - nx * .45], [by + ny * .45, by - ny * .45], color=color, lw=1.0, zorder=8)
    else:   # uno y solo uno
        for k in (.55, .95):
            bx, by = x + dx * k, y + dy * k
            ax.plot([bx + nx * .45, bx - nx * .45], [by + ny * .45, by - ny * .45], color=color, lw=1.0, zorder=8)


# ----------------------------------------------------------------- relaciones (pata de gallo)
def _marca(ax, p, direccion, tipo, color):
    """Terminación de la línea en el punto p. direccion = vector unitario que sale de la tabla."""
    (x, y), (dx, dy) = p, direccion
    nx, ny = -dy, dx
    if tipo == "muchos":
        base = (x + dx * 1.1, y + dy * 1.1)
        for s in (-1, 0, 1):
            ax.plot([base[0], x + nx * .5 * s], [base[1], y + ny * .5 * s], color=color, lw=1.1, zorder=8)
        bx, by = x + dx * 1.4, y + dy * 1.4
        ax.plot([bx + nx * .45, bx - nx * .45], [by + ny * .45, by - ny * .45], color=color, lw=1.1, zorder=8)
    else:   # uno y solo uno
        for k in (.55, .95):
            bx, by = x + dx * k, y + dy * k
            ax.plot([bx + nx * .45, bx - nx * .45], [by + ny * .45, by - ny * .45], color=color, lw=1.1, zorder=8)


def relacion(ax, puntos, ini="uno", fin="muchos", discontinua=False, color=LINEA, texto=None, pos_texto=None,
             fs=.5):
    """puntos: polilínea [(x, y), ...]; ini/fin: 'uno' o 'muchos'; fs: letra en unidades del dibujo."""
    xs, ys = zip(*puntos)
    ax.plot(xs, ys, color=color, lw=1.2, ls=(0, (5, 3)) if discontinua else "-", zorder=1.5)

    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; n = (dx * dx + dy * dy) ** .5
        return (dx / n, dy / n)
    _marca(ax, puntos[0], unit(puntos[0], puntos[1]), ini, color)
    _marca(ax, puntos[-1], unit(puntos[-1], puntos[-2]), fin, color)
    if texto:
        etiqueta(ax, pos_texto, texto, color, fs)


def etiqueta(ax, pos, texto, color, fs=.5):
    ax.text(pos[0], pos[1], texto, fontsize=F(fs), ha="center", va="center", color=color, zorder=9,
            bbox=dict(boxstyle="round,pad=.25", fc="white", ec=color, lw=.6))


def linea(ax, puntos, color=EXT):
    xs, ys = zip(*puntos)
    ax.plot(xs, ys, color=color, lw=1.2, ls=(0, (5, 3)), zorder=1.5)


def grupo(ax, bd, x0, y0, x1, y1, fs=.75):
    fc, ec = GRUPO[MOTOR[bd]]
    ax.add_patch(FancyBboxPatch((x0, y1), x1 - x0, y0 - y1, boxstyle="round,pad=0,rounding_size=.8",
                                fc=fc, ec=ec, lw=1.6, zorder=.5))
    ax.text(x0 + .8, y0 - 1.2, f"Base {bd}", fontsize=F(fs), fontweight="bold", color=ec, va="center", zorder=1)
    ax.text(x1 - .8, y0 - 1.2, f"{MOTOR[bd]} · {SERVICIO[bd]}", fontsize=F(fs * .68), color=ec, va="center",
            ha="right", zorder=1)


def fantasma(ax, nombre, bd, x, y, w=10.5):
    """Tabla de OTRA base, en gris: solo indica a dónde apunta un id."""
    ax.add_patch(Rectangle((x, y - 3), w, 3, fc="#F4F4F4", ec="#9A9A9A", lw=1, ls=(0, (4, 2)), zorder=3))
    ax.text(x + w / 2, y - 1, nombre, fontsize=F(.62), fontweight="bold", ha="center", va="center",
            color="#555", zorder=4)
    ax.text(x + w / 2, y - 2.1, f"(otra base: {bd})", fontsize=F(.5), ha="center", va="center",
            color="#777", style="italic", zorder=4)
    return {"izq": (x, y - 1.5), "der": (x + w, y - 1.5), "arriba": (x + w / 2, y), "abajo": (x + w / 2, y - 3)}


def nota(ax, x, y, texto, fs=.52):
    ax.text(x, y, texto, fontsize=F(fs), va="top", color=GRIS, linespacing=1.45)


def leyenda(ax, x, y, paso=18, fs=.55):
    items = [("P", "Clave primaria (PK)"), ("F", "Clave foránea (FK), misma base"),
             ("X", "Id de otro microservicio"), ("C", "Campo obligatorio (NOT NULL)"),
             ("N", "Campo opcional (NULL)")]
    t = Tabla.__new__(Tabla); t.ax = ax
    for i, (k, txt) in enumerate(items):
        cx = x + i * paso
        if k in ("C", "N"):
            t._icono(cx, y, "", k == "N")
        else:
            t._icono(cx, y, k, False)
        ax.text(cx + .6, y, txt, fontsize=F(fs), va="center", color="#222")


def lienzo(ancho, alto, escala=.2):
    global PU
    PU = escala * 72
    fig, ax = plt.subplots(figsize=(ancho * escala, alto * escala), dpi=220)
    ax.set_xlim(0, ancho); ax.set_ylim(-alto, 0); ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


def guardar(fig, nombre):
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / nombre, dpi=220, facecolor="white")
    plt.close(fig)
    print("figura:", nombre)


# ================================================================= 1. mapa general (las 13 tablas)
RESUMEN = {
    "usuario": ["id", "email", "nombres", "dni", "rol"],
    "token_cuenta": ["id", "usuario_id", "tipo"],
    "analisis": ["id", "codigo", "nombre", "precio"],
    "analisis_parametro": ["id", "analisis_id", "nombre", "unidad"],
    "cita": ["id", "codigo", "paciente_id", "medico_id", "estado", "total"],
    "cita_evento": ["id", "cita_id", "estado", "usuario_id"],
    "cita_analisis": ["cita_id", "analisis_id"],
    "pago": ["id", "cita_id", "metodo", "monto", "estado"],
    "comprobante": ["pago_id", "imagen"],
    "configuracion": ["clave", "texto", "binario"],
    "resultado": ["id", "cita_id", "paciente_id", "registrado_por_id", "validado_por_id", "codigo_verificacion"],
    "resultado_item": ["id", "resultado_id", "prueba", "valor"],
    "auditoria": ["id", "fecha", "usuario_id", "accion", "hash_anterior", "hash"],
}


def mapa_general():
    fig, ax = lienzo(94, 53)
    T = lambda n, x, y: Tabla(ax, n, x, y, RESUMEN[n], ancho=10.5, fuente=F(.68), tipos=False)   # noqa: E731
    ax.text(47, -1.0, "Modelo de datos de LabVirgen: 6 bases de datos y 13 tablas", fontsize=F(1.0),
            fontweight="bold", ha="center", va="center")
    ax.text(47, -2.4, "Línea negra = clave foránea real (dentro de una base).   Línea morada discontinua = "
            "solo se guarda el id de otro microservicio.", fontsize=F(.55), ha="center", va="center", color=GRIS)
    A, B, C = 1, 33.5, 66
    for bd, x0 in (("ms_usuario", A), ("ms_cita", B), ("ms_analisis", C)):
        grupo(ax, bd, x0, -5, x0 + 26.5, -24.5)
    for bd, x0 in (("ms_auditoria", A), ("ms_resultado", B), ("ms_pago", C)):
        grupo(ax, bd, x0, -31, x0 + 26.5, -48)
    y1, y2 = -7.8, -33.8
    u = T("usuario", A + 1, y1); tk = T("token_cuenta", A + 15, y1)
    c = T("cita", B + 1, y1); ev = T("cita_evento", B + 15, y1); ca = T("cita_analisis", B + 15, ev.y - ev.h - 1.3)
    a = T("analisis", C + 1, y1); ap = T("analisis_parametro", C + 15, y1)
    au = T("auditoria", A + 1, y2)
    r = T("resultado", B + 1, y2); ri = T("resultado_item", B + 15, y2)
    p = T("pago", C + 1, y2); co = T("comprobante", C + 15, y2); cf = T("configuracion", C + 15, co.y - co.h - 1.3)

    # FK reales
    def fk(t1, c1, t2, c2, ini="uno", fin="muchos", disc=False):
        xm = (t1.x + t1.w + t2.x) / 2
        relacion(ax, [t1.der(c1), (xm, t1.fila[c1]), (xm, t2.fila[c2]), t2.izq(c2)], ini, fin, disc)
    fk(u, "id", tk, "usuario_id"); fk(c, "id", ev, "cita_id"); fk(c, "id", ca, "cita_id")
    fk(a, "id", ap, "analisis_id"); fk(r, "id", ri, "resultado_id"); fk(p, "id", co, "pago_id", "uno", "uno", True)
    etiqueta(ax, (C + 13, co.y - co.h - .2), "misma clave 1:1", LINEA, .42)

    # referencias por id entre microservicios
    relacion(ax, [c.izq("paciente_id"), (31, c.fila["paciente_id"]), (31, -4.3), (5, -4.3), (5, u.y)],
             "muchos", "uno", True, EXT, "paciente_id\nmedico_id", (31, -13.5))
    linea(ax, [c.izq("medico_id"), (31, c.fila["medico_id"]), (31, c.fila["paciente_id"])])
    relacion(ax, [ev.arriba(), (ev.x + ev.w / 2, -3.6), (9, -3.6), (9, u.y)], "muchos", "uno", True, EXT,
             "cita_evento.usuario_id (quién cambió el estado)", (40, -3.6), .45)
    relacion(ax, [ca.der("analisis_id"), (63, ca.fila["analisis_id"]), (63, a.fila["id"]), a.izq("id")],
             "muchos", "uno", True, EXT, "analisis_id", (63, -16))
    relacion(ax, [au.arriba(), (au.x + au.w / 2, u.y - u.h)], "muchos", "uno", True, EXT,
             "usuario_id", (au.x + au.w / 2, -27.8))
    relacion(ax, [r.arriba(), (r.x + r.w / 2, c.y - c.h)], "uno", "uno", True, EXT,
             "cita_id", (r.x + r.w / 2, -27.8))
    relacion(ax, [r.izq("paciente_id"), (30, r.fila["paciente_id"]), (30, -21.5), (10.5, -21.5), (10.5, u.y - u.h)],
             "muchos", "uno", True, EXT, "paciente_id\nregistrado_por_id\nvalidado_por_id", (30, -40.5))
    for k in ("registrado_por_id", "validado_por_id"):
        linea(ax, [r.izq(k), (30, r.fila[k]), (30, r.fila["paciente_id"])])
    relacion(ax, [p.izq("cita_id"), (63.5, p.fila["cita_id"]), (63.5, -27.5), (43, -27.5), (43, c.y - c.h)],
             "uno", "uno", True, EXT, "cita_id (un pago por cita)", (54, -27.5))
    leyenda(ax, 3, -50.8, fs=.62)
    guardar(fig, "er_mapa_general.png")


# ================================================================= 2. una figura por base (todas las columnas)
def er_usuario():
    fig, ax = lienzo(44, 37)
    grupo(ax, "ms_usuario", .5, -.5, 43.5, -36.5)
    u = Tabla(ax, "usuario", 2.5, -3.2, ancho=15)
    tk = Tabla(ax, "token_cuenta", 26.5, -3.2, ancho=15)
    relacion(ax, [u.der("id"), (22, u.fila["id"]), (22, tk.fila["usuario_id"]), tk.izq("usuario_id")])
    etiqueta(ax, (22, -16), "1 usuario tiene\nmuchos tokens", LINEA)
    nota(ax, 26.5, tk.y - tk.h - 1.2, "tipo de token:\n  VERIFICAR · RESTABLECER · INVITACION\n"
         "Se guarda el hash del token,\nnunca el token.\n\nrol del usuario:\n  PACIENTE · MEDICO · PERSONAL · ADMIN\n\n"
         "password guarda el hash BCrypt.\nversion_sesion sube al cerrar\ntodas las sesiones.")
    guardar(fig, "er_ms_usuario.png")


def er_analisis():
    fig, ax = lienzo(44, 18.5)
    grupo(ax, "ms_analisis", .5, -.5, 43.5, -18)
    a = Tabla(ax, "analisis", 2.5, -3.2, ancho=15)
    ap = Tabla(ax, "analisis_parametro", 26.5, -3.2, ancho=15)
    relacion(ax, [a.der("id"), (22, a.fila["id"]), (22, ap.fila["analisis_id"]), ap.izq("analisis_id")])
    etiqueta(ax, (22, -12), "1 análisis tiene\nmuchos parámetros", LINEA)
    nota(ax, 26.5, ap.y - ap.h - .8, "Ej.: Hemograma → hemoglobina,\nleucocitos, plaquetas…")
    guardar(fig, "er_ms_analisis.png")


def er_cita():
    fig, ax = lienzo(55.5, 38)
    grupo(ax, "ms_cita", .5, -2, 42.5, -37.5)
    c = Tabla(ax, "cita", 2.5, -4.7, ancho=15)
    ev = Tabla(ax, "cita_evento", 26, -4.7, ancho=15)
    ca = Tabla(ax, "cita_analisis", 26, ev.y - ev.h - 2, ancho=15)
    relacion(ax, [c.der("id"), (21.8, c.fila["id"]), (21.8, ev.fila["cita_id"]), ev.izq("cita_id")])
    relacion(ax, [(c.x + c.w, c.fila["id"]), (21.8, c.fila["id"]), (21.8, ca.fila["cita_id"]), ca.izq("cita_id")])
    etiqueta(ax, (21.8, -14), "1 cita tiene\nmuchos eventos\ny análisis", LINEA)
    fu = fantasma(ax, "usuario", "ms_usuario", 44.5, -6)
    fa = fantasma(ax, "analisis", "ms_analisis", 44.5, ca.y - .5)
    relacion(ax, [ca.der("analisis_id"), (43.5, ca.fila["analisis_id"]), (43.5, fa["izq"][1]), fa["izq"]],
             "muchos", "uno", True, EXT)
    relacion(ax, [ev.der("usuario_id"), (43.5, ev.fila["usuario_id"]), (43.5, fu["izq"][1]), fu["izq"]],
             "muchos", "uno", True, EXT)
    relacion(ax, [c.izq("paciente_id"), (1.5, c.fila["paciente_id"]), (1.5, -1.0), (fu["arriba"][0], -1.0),
                  fu["arriba"]], "muchos", "uno", True, EXT, "paciente_id y medico_id → usuario.id", (24, -1.0))
    linea(ax, [c.izq("medico_id"), (1.5, c.fila["medico_id"]), (1.5, c.fila["paciente_id"])])
    nota(ax, 26, ca.y - ca.h - 1.2, "estado:\n  PENDIENTE → RECIBIDA → EN_ANALISIS\n  → EN_VALIDACION → PUBLICADA\n"
         "  (o CANCELADA)\nmodalidad: SEDE · DOMICILIO\n\nLos datos del paciente se copian\na la cita al reservar.")
    guardar(fig, "er_ms_cita.png")


def er_pago():
    fig, ax = lienzo(55.5, 27.5)
    grupo(ax, "ms_pago", .5, -2, 42.5, -27)
    p = Tabla(ax, "pago", 2.5, -4.7, ancho=15)
    co = Tabla(ax, "comprobante", 26, -4.7, ancho=15)
    cf = Tabla(ax, "configuracion", 26, co.y - co.h - 2, ancho=15)
    relacion(ax, [p.der("id"), (21.8, p.fila["id"]), (21.8, co.fila["pago_id"]), co.izq("pago_id")], "uno", "uno",
             True, LINEA)
    etiqueta(ax, (21.8, -10), "misma clave\n(1 : 1)", LINEA)
    fc = fantasma(ax, "cita", "ms_cita", 44.5, -6)
    relacion(ax, [p.izq("cita_id"), (1.5, p.fila["cita_id"]), (1.5, -1.0), (fc["arriba"][0], -1.0), fc["arriba"]],
             "uno", "uno", True, EXT, "cita_id → cita.id (un pago por cita)", (24, -1.0))
    nota(ax, 26, cf.y - cf.h - 1.0, "metodo: YAPE · PLIN · TRANSFERENCIA · SEDE\nestado: PENDIENTE → POR_CONFIRMAR\n"
         "        → CONFIRMADO / RECHAZADO\nconfiguracion: datos y QR de Yape, Plin\ny cuenta bancaria.")
    guardar(fig, "er_ms_pago.png")


def er_resultado():
    fig, ax = lienzo(55.5, 29)
    grupo(ax, "ms_resultado", .5, -2, 42.5, -26)
    r = Tabla(ax, "resultado", 2.5, -4.7, ancho=15)
    ri = Tabla(ax, "resultado_item", 26, -4.7, ancho=15)
    relacion(ax, [r.der("id"), (21.8, r.fila["id"]), (21.8, ri.fila["resultado_id"]), ri.izq("resultado_id")])
    etiqueta(ax, (21.8, -14), "1 resultado\ntiene muchas\npruebas", LINEA)
    fc = fantasma(ax, "cita", "ms_cita", 44.5, -6)
    fu = fantasma(ax, "usuario", "ms_usuario", 44.5, -17)
    relacion(ax, [r.izq("cita_id"), (1.6, r.fila["cita_id"]), (1.6, -1.0), (fc["arriba"][0], -1.0), fc["arriba"]],
             "uno", "uno", True, EXT, "cita_id → cita.id (un resultado por cita)", (24, -1.0))
    relacion(ax, [r.izq("paciente_id"), (1.0, r.fila["paciente_id"]), (1.0, -27.6), (fu["abajo"][0], -27.6),
                  fu["abajo"]], "muchos", "uno", True, EXT,
             "paciente_id, registrado_por_id y validado_por_id → usuario.id", (24, -27.6))
    for k in ("registrado_por_id", "validado_por_id"):
        linea(ax, [r.izq(k), (1.0, r.fila[k])])
    nota(ax, 26, ri.y - ri.h - 1.0, "Regla: registrado_por_id ≠ validado_por_id\n(quien registra no puede validar).\n"
         "codigo_verificacion va en el QR del PDF.")
    guardar(fig, "er_ms_resultado.png")


def er_auditoria():
    fig, ax = lienzo(55.5, 20)
    grupo(ax, "ms_auditoria", .5, -.5, 42.5, -19.5)
    au = Tabla(ax, "auditoria", 2.5, -3.2, ancho=15)
    fu = fantasma(ax, "usuario", "ms_usuario", 44.5, au.fila["usuario_id"] + 1.5)
    relacion(ax, [au.der("usuario_id"), fu["izq"]], "muchos", "uno", True, EXT, "usuario_id → usuario.id",
             (32, au.fila["usuario_id"]))
    y = -12
    for i, x in enumerate((20, 27.5, 35)):
        ax.add_patch(FancyBboxPatch((x, y - 1.9), 6, 3.8, boxstyle="round,pad=0,rounding_size=.4",
                                    fc="#F7F0FB", ec=EXT, lw=1))
        ax.text(x + 3, y + 1.0, f"fila {i + 1}", fontsize=F(.55), ha="center", va="center", fontweight="bold")
        ax.text(x + 3, y - .6, f"hash = H{i + 1}\nanterior = {'—' if i == 0 else f'H{i}'}", fontsize=F(.47),
                ha="center", va="center")
        if i:
            ax.annotate("", (x, y), (x - 1.5, y), arrowprops=dict(arrowstyle="->", color=EXT, lw=1.2))
    nota(ax, 20, -14.6, "Cada fila guarda el hash SHA-256 de la anterior.\nDos triggers impiden UPDATE y DELETE:\n"
         "si alguien altera una fila, la cadena se rompe.", .5)
    guardar(fig, "er_ms_auditoria.png")


def leyenda_png():
    fig, ax = lienzo(60, 6.4)
    t = Tabla.__new__(Tabla); t.ax = ax
    fs = .62
    for (k, txt), (x, y) in zip([("P", "Clave primaria (PK)"), ("F", "Clave foránea (FK) en la misma base"),
                                  ("X", "Id de otro microservicio (sin FK)"), ("C", "Campo obligatorio (NOT NULL)"),
                                  ("N", "Campo opcional (puede ser NULL)")],
                                 [(1.5, -1), (21.5, -1), (41.5, -1), (1.5, -2.7), (21.5, -2.7)]):
        t._icono(x, y, "" if k in "CN" else k, k == "N")
        ax.text(x + .6, y, txt, fontsize=F(fs), va="center")
    relacion(ax, [(1, -4.9), (6.5, -4.9)], "uno", "muchos")
    ax.text(7.2, -4.9, "uno a muchos (1 : N)", fontsize=F(fs), va="center")
    relacion(ax, [(21, -4.9), (26.5, -4.9)], "uno", "uno")
    ax.text(27.2, -4.9, "uno a uno (1 : 1)", fontsize=F(fs), va="center")
    relacion(ax, [(41, -4.9), (46.5, -4.9)], "muchos", "uno", True, EXT)
    ax.text(47.2, -4.9, "id de otro microservicio", fontsize=F(fs), va="center")
    guardar(fig, "er_leyenda.png")


# ================================================================= 3. quién llama a quién (OpenFeign)
def figura_feign():
    fig, ax = lienzo(60, 38)
    pos = {"analisis": (30, -5), "usuario": (8, -12), "auditoria": (52, -12), "cita": (30, -19),
           "resultado": (8, -29), "pago": (52, -29)}
    sub = {"usuario": "cuentas y sesión", "analisis": "catálogo", "cita": "reservas", "pago": "cobros",
           "resultado": "resultados y PDF", "auditoria": "bitácora"}
    llamadas = [  # (quien llama, a quien, que pide, curva, posición de la etiqueta 0..1)
        ("cita", "usuario", "datos del paciente\ny del médico", .25, .5),
        ("usuario", "cita", "citas del\npaciente", .25, .5),
        ("cita", "analisis", "nombres y\nprecios", 0, .5),
        ("cita", "pago", "crear y leer\nel pago", .25, .5),
        ("pago", "cita", "datos de\nla cita", .25, .5),
        ("resultado", "cita", "cita y cambio\nde estado", 0, .55),
        ("resultado", "usuario", "datos del\nvalidador", 0, .5),
        ("resultado", "analisis", "parámetros\ny rangos", 0, .3),
        ("analisis", "pago", "datos de Yape\ny Plin (chat)", 0, .72),
    ]
    BW, BH = 12.4, 5.2

    def borde(c, u):
        k = min((BW / 2) / max(abs(u[0]), 1e-6), (BH / 2) / max(abs(u[1]), 1e-6))
        return (c[0] + u[0] * k, c[1] + u[1] * k)
    for a, b, t, rad, f in llamadas:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        dx, dy = x2 - x1, y2 - y1; n = (dx * dx + dy * dy) ** .5; ux, uy = dx / n, dy / n
        s = borde(pos[a], (ux, uy)); e = borde(pos[b], (-ux, -uy))
        ax.annotate("", e, s, arrowprops=dict(arrowstyle="-|>", color="#2F6EA8", lw=1.5, mutation_scale=15,
                                              connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
        L = ((e[0] - s[0]) ** 2 + (e[1] - s[1]) ** 2) ** .5
        mx, my = s[0] + (e[0] - s[0]) * f, s[1] + (e[1] - s[1]) * f
        if rad:
            mx += uy * rad * L / 2; my -= ux * rad * L / 2
        ax.text(mx, my, t, fontsize=F(.62), ha="center", va="center", color="#1F4E79", zorder=7,
                bbox=dict(boxstyle="round,pad=.2", fc="white", ec="none", alpha=.95))
    for n, (x, y) in pos.items():
        aud = n == "auditoria"
        ax.add_patch(FancyBboxPatch((x - BW / 2, y - BH / 2), BW, BH, boxstyle="round,pad=0,rounding_size=.6",
                                    fc="#F7F0FB" if aud else "#FFFFFF", ec=EXT if aud else "#333", lw=1.5,
                                    ls=(0, (4, 2)) if aud else "-", zorder=5))
        ax.text(x, y + .8, f"ms-{n}-service", fontsize=F(.8), fontweight="bold", ha="center", va="center",
                zorder=6)
        ax.text(x, y - 1.1, sub[n], fontsize=F(.62), ha="center", va="center", color=GRIS, zorder=6)
    ax.text(52, -16.2, "Los otros 5 servicios le envían\ncada acción para registrarla\n(no se dibuja para no "
            "llenar\nde flechas).", fontsize=F(.55), ha="center", va="top", color="#5B2C83", linespacing=1.35)
    ax.text(30, -34.2, "Flecha A → B: el servicio A le pide datos a B con OpenFeign (HTTP), buscando a B en Eureka.",
            fontsize=F(.58), ha="center", color=GRIS)
    ax.text(30, -36.0, "Además, cada servicio pregunta a ms-usuario si la sesión sigue activa. Toda llamada tiene "
            "Circuit Breaker y fallback.", fontsize=F(.58), ha="center", color=GRIS)
    guardar(fig, "feign_quien_llama.png")


# ================================================================= 4. recorrido de la muestra
def figura_estados():
    fig, ax = lienzo(60, 24)
    pasos = [
        ("PENDIENTE", "Reservada", "El paciente\nreserva", "cita\ncita_analisis\npago (PENDIENTE)"),
        ("RECIBIDA", "Muestra recibida", "El personal recibe\nla muestra", "cita_evento\npago CONFIRMADO"),
        ("EN_ANALISIS", "En análisis", "El técnico\nregistra valores", "resultado\nresultado_item"),
        ("EN_VALIDACION", "En validación", "Otro profesional\nrevisa y valida", "resultado.\nvalidado_por_id"),
        ("PUBLICADA", "Publicado", "El paciente baja\nel PDF con QR", "resultado.\ncodigo_verificacion"),
    ]
    w, gap = 10.4, 1.5
    for i, (e, et, quien, tabla) in enumerate(pasos):
        x = .5 + i * (w + gap)
        oscuro = i == 4
        ax.add_patch(FancyBboxPatch((x, -8.2), w, 5.4, boxstyle="round,pad=0,rounding_size=.5",
                                    fc="#2F3640" if oscuro else "#FFFFFF", ec="#2F3640", lw=1.5))
        ax.text(x + w / 2, -4.6, e, fontsize=F(.72), fontweight="bold", ha="center", va="center",
                color="white" if oscuro else "#1F1F1F")
        ax.text(x + w / 2, -6.6, f"«{et}»", fontsize=F(.6), ha="center", va="center",
                color="#DDDDDD" if oscuro else GRIS)
        ax.text(x + w / 2, -11.2, quien, fontsize=F(.6), ha="center", va="center")
        ax.add_patch(FancyBboxPatch((x + .3, -19.4), w - .6, 5.0, boxstyle="round,pad=0,rounding_size=.4",
                                    fc="#EAF2FB", ec="#2F6EA8", lw=.9))
        ax.text(x + w / 2, -16.9, tabla, fontsize=F(.56), ha="center", va="center", color="#1F4E79",
                family="monospace")
        if i < 4:
            ax.annotate("", (x + w + gap, -5.5), (x + w, -5.5),
                        arrowprops=dict(arrowstyle="-|>", color="#2F3640", lw=1.5, mutation_scale=14,
                                        shrinkA=0, shrinkB=0))
    ax.text(.5, -1.4, "Estado de la cita (columna cita.estado)", fontsize=F(.62), fontweight="bold", color="#2F3640")
    ax.text(.5, -9.3, "¿Quién lo hace?", fontsize=F(.55), fontweight="bold", color=GRIS)
    ax.text(.5, -13.6, "¿Qué se guarda?", fontsize=F(.55), fontweight="bold", color="#2F6EA8")
    ax.text(30, -21.6, "Antes de PUBLICADA la cita puede pasar a CANCELADA. Cada cambio de estado agrega una fila en "
            "cita_evento y otra en auditoria.", fontsize=F(.55), ha="center", color="#B03A2E")
    guardar(fig, "recorrido_estados.png")


if __name__ == "__main__":
    mapa_general(); leyenda_png()
    er_usuario(); er_analisis(); er_cita(); er_pago(); er_resultado(); er_auditoria()
    figura_feign(); figura_estados()
