#!/usr/bin/env python3
"""Flujo de una muestra por roles, con la pantalla y el botón de cada paso. Uso: python3 docs/estudio/generar_flujo_roles.py"""
import subprocess, sys, tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "gestion")); sys.path.insert(0, str(AQUI.parent / "manuales"))
import generar_informe as GI   # noqa: E402
gm = GI.gm
ARCHIVO = "Flujo_de_Roles_LabVirgen"
FIG = AQUI / "figuras" / "flujo_roles.png"

CARRILES = [("Paciente", "#E8F1FB"), ("Personal\nRecepción y caja", "#EEF7EE"), ("Personal\nTecnólogo", "#FFF6E5"),
            ("Otro personal\no Administrador\n(validador)", "#FBEDED"), ("Médico", "#F2EEF9")]
ESTADOS = [("RESERVADA", 0, 3, "#9AA5B1"), ("MUESTRA RECIBIDA", 3, 5, "#3F6E9A"), ("EN\nANÁLISIS", 5, 6, "#C07A00"),
           ("EN\nVALIDACIÓN", 6, 7, "#B3261E"), ("PUBLICADO", 7, 9, "#2E7D32")]
# (columna, carril, número, pantalla, botón)
PASOS = [
    (0, 0, 1, "Reservar", "«Reservar cita»"),
    (1, 0, 2, "Inicio", "«Pagar en línea»\n(sube la captura)"),
    (2, 1, 3, "Pagos", "«Confirmar»\n(u «Observar»)"),
    (3, 1, 4, "Agenda → abrir cita", "«Recibir muestra»"),
    (4, 1, 5, "Agenda → abrir cita", "Elige el médico\n(opcional)"),
    (5, 2, 6, "Agenda → abrir cita", "«Iniciar análisis»"),
    (6, 2, 7, "Laboratorio → En análisis", "Escribe valores y\n«Guardar y enviar\na validación»"),
    (7, 3, 8, "Laboratorio → Por validar", "«Validar y publicar»\n(o «Devolver»)"),
]


def figura():
    W, H = 9, len(CARRILES)
    fig, ax = plt.subplots(figsize=(19, 9.4))
    ax.set_xlim(-1.45, W + 0.05); ax.set_ylim(-0.2, H + 0.85); ax.axis("off")
    for i, (nombre, color) in enumerate(CARRILES):
        y = H - 1 - i
        ax.add_patch(plt.Rectangle((-1.45, y), W + 1.5, 1, facecolor=color, edgecolor="#9aa", lw=0.8))
        ax.add_patch(plt.Rectangle((-1.45, y), 1.4, 1, facecolor="#1F3A5F", edgecolor="#9aa", lw=0.8))
        ax.text(-0.75, y + 0.5, nombre, ha="center", va="center", color="white", fontsize=12, fontweight="bold")
    for nombre, a, b, color in ESTADOS:
        ax.add_patch(plt.Rectangle((a + 0.03, H + 0.1), b - a - 0.06, 0.65, facecolor=color, edgecolor="none"))
        ax.text((a + b) / 2, H + 0.425, nombre, ha="center", va="center", color="white", fontsize=10.5, fontweight="bold")
    ax.text(-0.75, H + 0.425, "Estado de la cita\ndespués del paso", ha="center", va="center", fontsize=11, fontweight="bold", color="#1F3A5F")

    centros = {}
    for col, car, n, pantalla, boton in PASOS:
        x, y = col + 0.5, H - 1 - car + 0.5
        borde = "#B3261E" if n == 6 else "#1F3A5F"
        ax.add_patch(FancyBboxPatch((x - 0.44, y - 0.38), 0.88, 0.76, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    facecolor="white", edgecolor=borde, lw=2.6 if n == 6 else 1.5, zorder=3))
        ax.add_patch(plt.Circle((x - 0.36, y + 0.3), 0.11, color=borde, zorder=4))
        ax.text(x - 0.36, y + 0.3, str(n), ha="center", va="center", color="white", fontsize=11, fontweight="bold", zorder=5)
        ax.text(x + 0.06, y + 0.22, pantalla, ha="center", va="center", fontsize=6.9, color="#555", style="italic", zorder=5)
        ax.text(x, y - 0.1, boton, ha="center", va="center", fontsize=8.2, fontweight="bold", color="#111", zorder=5)
        centros[n] = (x, y)
    # fin: paciente y médico descargan
    for car, txt in ((0, "Le llega un correo\ny pulsa «Descargar PDF»"), (4, "Mis casos\n→ «Descargar PDF»")):
        x, y = 8.5, H - 1 - car + 0.5
        ax.add_patch(FancyBboxPatch((x - 0.44, y - 0.33), 0.88, 0.66, boxstyle="round,pad=0.02,rounding_size=0.25",
                                    facecolor="#E7F4E8", edgecolor="#2E7D32", lw=1.8, zorder=3))
        ax.text(x, y, "9. " + txt, ha="center", va="center", fontsize=8.2, fontweight="bold", zorder=5)
        centros[("fin", car)] = (x, y)

    def flecha(a, b, color="#1F3A5F", estilo="-"):
        (x1, y1), (x2, y2) = a, b
        if abs(y1 - y2) < 0.01:
            p1, p2 = (x1 + 0.45, y1), (x2 - 0.45, y2)
        elif abs(x1 - x2) < 0.01:
            p1, p2 = (x1, y1 - 0.39 if y2 < y1 else y1 + 0.39), (x2, y2 + 0.34 if y2 < y1 else y2 - 0.34)
        else:
            p1, p2 = (x1 + 0.45, y1), (x2 - 0.45, y2)
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=16, color=color, lw=1.6, linestyle=estilo,
                                     connectionstyle="arc3,rad=0" if abs(y1 - y2) < 0.01 else "angle3,angleA=0,angleB=90", zorder=2))
    for a, b in [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)]:
        flecha(centros[a], centros[b])
    flecha(centros[8], centros[("fin", 0)], "#2E7D32"); flecha(centros[8], centros[("fin", 4)], "#2E7D32")
    ax.text(8.5, H - 1 - 2 + 0.5, "«Devolver» regresa\nla muestra a\nEN ANÁLISIS (paso 7)", ha="center", va="center", fontsize=9,
            color="#B3261E", style="italic")
    fig.savefig(FIG, dpi=170, bbox_inches="tight"); plt.close(fig)


class Doc(GI.Informe):
    def h1(self, texto, salto=False):
        self.n1 += 1; self.n2 = self.n3 = 0
        self.doc.add_heading(f"{self.n1}. {texto.upper()}", level=1)

    def guardar(self, construir):
        self.reiniciar(); construir(self)
        destino = AQUI / f"{ARCHIVO}.docx"; self.doc.save(destino)
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/p", "--headless", "--convert-to", "pdf",
                            "--outdir", str(AQUI), str(destino)], check=True, capture_output=True, timeout=300)


def construir(m):
    t = m.doc.add_paragraph(); t.alignment = gm.WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("LabVirgen: flujo de una muestra por roles"); r.bold = True; r.font.size = gm.Pt(18)
    m.p("Qué hace cada rol, en qué pantalla y con qué botón, desde la reserva hasta el informe con QR.", centro=True)

    m.h1("La idea en una línea")
    m.p("La muestra pasa por **5 estados**, y cada estado lo mueve una persona distinta con **un botón**: "
        "**Reservada → Muestra recibida → En análisis → En validación → Publicado**.")
    m.nota("Lo más importante", "Los resultados solo se pueden escribir cuando la muestra está **En análisis**. Si en "
           "Laboratorio aparece en el grupo **Muestras recibidas**, todavía falta un paso: ir a **Agenda**, abrir la cita y "
           "pulsar **«Iniciar análisis»**.")

    m.h1("Los roles")
    m.tabla("Quién es quién", ["Rol en el sistema", "Persona de la simulación", "Su menú"], [
        ("Paciente", "La persona que se hace el análisis", "Inicio · Reservar · Mi cuenta"),
        ("Personal", "Recepción y caja (puede ser la misma persona que el tecnólogo)", "Agenda · Laboratorio · Pagos · Pacientes"),
        ("Personal", "Tecnólogo médico: hace el análisis y escribe los resultados", "Agenda · Laboratorio · Pagos · Pacientes"),
        ("Otro personal o Administrador", "Validador: revisa y publica (no puede ser quien escribió los resultados)", "Laboratorio"),
        ("Médico", "El doctor que pidió el análisis", "Mis casos · Mi cuenta"),
        ("Administrador", "La dirección: crea las cuentas del personal y del médico, y ve la auditoría", "Todo lo del personal y más"),
    ], [4, 8.2, 4.8], tam=9.5)
    m.p("Recepción, caja y tecnólogo usan el **mismo rol (Personal)**: el sistema no los separa. En la simulación pueden ser "
        "dos personas distintas con dos cuentas de personal.")

    m._seccion(True)
    m.h1("El diagrama del flujo")
    m.figura([FIG], "Flujo de una muestra: quién pulsa cada botón y cómo cambia el estado", ancho=26.2, alto_max=15.6)
    m._seccion(False)

    m.h1("Paso a paso")
    m.tabla("Cada paso con su pantalla y su botón", ["N.°", "Quién", "Pantalla", "Botón", "Estado después"], [
        ("1", "Paciente", "Reservar", "Reservar cita", "Reservada"),
        ("2", "Paciente", "Inicio (su cita)", "Pagar en línea, y sube la captura del Yape, Plin o transferencia", "Reservada"),
        ("3", "Recepción", "Pagos", "Confirmar (u Observar si la captura está mal)", "Reservada"),
        ("4", "Recepción", "Agenda → abrir la cita", "Recibir muestra (si no pagó en línea, cobra en sede ahí mismo)", "Muestra recibida"),
        ("5", "Recepción o admin", "Agenda → abrir la cita", "Elegir el médico en «Médico asignado» (opcional)", "Muestra recibida"),
        ("6", "Tecnólogo", "Agenda → abrir la cita", "Iniciar análisis", "En análisis"),
        ("7", "Tecnólogo", "Laboratorio → grupo «En análisis»", "Escribir los valores y Guardar y enviar a validación", "En validación"),
        ("8", "Otro personal o admin", "Laboratorio → grupo «Por validar»", "Validar y publicar (o Devolver)", "Publicado"),
        ("9", "Paciente y médico", "Inicio / Mis casos", "Descargar PDF (informe con QR)", "—"),
    ], [1, 3, 4.2, 6.2, 2.6], tam=9)

    m.h1("Si no pueden cargar los resultados")
    m.p("En la pantalla **Laboratorio**, la lista de la izquierda agrupa las muestras. El grupo dice qué falta:")
    m.tabla("Dónde está la muestra y qué hacer", ["Dónde aparece", "Qué significa", "Qué hacer"], [
        ("No aparece en Laboratorio", "Todavía no se recibió la muestra (está «Reservada»).",
         "Agenda → abrir la cita → «Recibir muestra». Antes, el pago debe estar confirmado o cobrarse en sede."),
        ("Grupo «Muestras recibidas»", "La muestra está en el laboratorio, pero el análisis no empezó. Sale el aviso «Primero marca la muestra como En análisis».",
         "Agenda → abrir la cita → «Iniciar análisis». Luego volver a Laboratorio."),
        ("Grupo «En análisis»", "Ya se pueden escribir los valores.", "Llenar los valores y pulsar «Guardar y enviar a validación»."),
        ("Grupo «Por validar»", "Ya se escribieron los resultados; falta la revisión.",
         "Otra cuenta de personal o el administrador pulsa «Validar y publicar». Quien los escribió no puede validarlos."),
    ], [3.6, 6.4, 7], tam=9.5)

    m.h1("Reglas que hay que recordar")
    m.vinetas([
        "**Sin pago no hay muestra:** «Recibir muestra» exige el pago confirmado o el cobro en sede.",
        "**Doble verificación:** quien escribe los resultados no puede validarlos. Usen dos cuentas de personal, o una de personal y la del administrador.",
        "**El médico solo ve lo que se le asigna** en el paso 5.",
        "**El paciente solo puede cancelar** mientras la cita está «Reservada».",
        "**Todo queda registrado:** el administrador ve en Auditoría quién hizo cada paso y cuándo.",
    ])


if __name__ == "__main__":
    figura()
    Doc("Flujo de roles", "", ARCHIVO).guardar(construir)
