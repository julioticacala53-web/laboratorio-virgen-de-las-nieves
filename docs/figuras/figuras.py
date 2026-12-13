"""Figuras de la guía de microservicios, con el estilo de las guías del docente.

    python3 figuras.py      → genera los PNG en esta misma carpeta
"""
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.family"] = "Liberation Sans"
AQUI = pathlib.Path(__file__).parent
GRIS = "#6b6b6b"
BORDE = "#777777"
RESALTE = "#e8ebf2"


class Lienzo:
    def __init__(self, ancho, alto):
        self.fig, self.ax = plt.subplots(figsize=(ancho / 100, alto / 100), dpi=200)
        self.ax.set_xlim(0, ancho)
        self.ax.set_ylim(alto, 0)
        self.ax.axis("off")
        self.cajas = {}

    def caja(self, clave, x, y, w, h, titulo, sub="", principal=False, tam=13):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=12",
                                         fc=RESALTE if principal else "white", ec="#222" if principal else BORDE,
                                         lw=2.6 if principal else 1.2, zorder=2))
        if sub:
            self.ax.text(x + w / 2, y + h * 0.38, titulo, ha="center", va="center", fontsize=tam, fontweight="bold", color="#111", zorder=3)
            self.ax.text(x + w / 2, y + h * 0.70, sub, ha="center", va="center", fontsize=tam - 2.5, color=GRIS, zorder=3)
        else:
            self.ax.text(x + w / 2, y + h / 2, titulo, ha="center", va="center", fontsize=tam, fontweight="bold", color="#111", zorder=3)
        self.cajas[clave] = (x, y, w, h)

    def punto(self, clave, lado, f=0.5):
        x, y, w, h = self.cajas[clave]
        return {"izq": (x, y + h * f), "der": (x + w, y + h * f), "arr": (x + w * f, y), "aba": (x + w * f, y + h)}[lado]

    def flecha(self, a, b, texto="", punteada=False, dx=0, dy=-10, tam=10.5, ha="center"):
        self.ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, color=GRIS, lw=1.4,
                                          linestyle=(0, (5, 4)) if punteada else "-", zorder=1, shrinkA=0, shrinkB=0))
        if texto:
            self.ax.text((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, texto, ha=ha, va="center", fontsize=tam, color=GRIS, zorder=3,
                         bbox=dict(fc="white", ec="none", pad=1.5))

    def linea(self, puntos, texto="", punteada=False, dx=0, dy=-10):
        """Línea quebrada: los primeros tramos sin punta y el último con flecha."""
        xs, ys = zip(*puntos[:-1])
        self.ax.plot(xs, ys, color=GRIS, lw=1.4, linestyle=(0, (5, 4)) if punteada else "-", zorder=1)
        self.flecha(puntos[-2], puntos[-1], punteada=punteada)
        if texto:
            self.ax.text(puntos[0][0] + dx, puntos[0][1] + dy, texto, fontsize=10.5, color=GRIS, zorder=3,
                         bbox=dict(fc="white", ec="none", pad=1.5))

    def texto(self, x, y, t, tam=10.5, color=GRIS, ha="center", peso="normal"):
        self.ax.text(x, y, t, ha=ha, va="center", fontsize=tam, color=color, fontweight=peso, zorder=3)

    def guardar(self, nombre):
        self.fig.savefig(AQUI / nombre, bbox_inches="tight", pad_inches=0.15, facecolor="white")
        plt.close(self.fig)
        print("  ", nombre)


SERVICIOS = [  # clave, nombre, sub, base
    ("usu", "ms-usuario-service", ":8081 · cuentas y sesión", "PostgreSQL · ms_usuario"),
    ("ana", "ms-analisis-service", ":8082 y :8083 · catálogo", "MySQL · ms_analisis"),
    ("cit", "ms-cita-service", ":8084 · reservas", "PostgreSQL · ms_cita"),
    ("pag", "ms-pago-service", ":8085 · Yape y cobros", "MySQL · ms_pago"),
    ("res", "ms-resultado-service", ":8086 · resultados y PDF", "PostgreSQL · ms_resultado"),
    ("aud", "ms-auditoria-service", ":8087 · bitácora", "PostgreSQL · ms_auditoria"),
]


def arquitectura():
    L = Lienzo(1500, 900)
    L.caja("cli", 40, 60, 230, 90, "Navegador", "portal React")
    L.caja("web", 330, 60, 250, 90, "web (Caddy)", ":443 · HTTPS, /api/*")
    L.caja("gw", 650, 60, 300, 90, "ms-gateway-server", ":8080 · punto de entrada", principal=True)
    L.caja("eu", 1060, 60, 260, 90, "ms-eureka-server", ":8761 · registro")
    L.caja("cfg", 1060, 200, 260, 90, "ms-config-server", ":7070 · configuración")
    L.caja("git", 1060, 340, 260, 90, "GitHub", "ProyectoMS/clinica-config")
    L.flecha(L.punto("cli", "der"), L.punto("web", "izq"))
    L.flecha(L.punto("web", "der"), L.punto("gw", "izq"))
    L.flecha(L.punto("gw", "der"), L.punto("eu", "izq"), "¿dónde está?", dy=-14)
    L.flecha(L.punto("git", "arr"), L.punto("cfg", "aba"), "lee los yml", punteada=True, dx=60, dy=0)
    L.linea([L.punto("cfg", "izq"), (1000, 245), (1000, 470)], punteada=True)
    L.texto(988, 420, "configuración a todos", ha="right")
    ancho, sep, y = 205, 25, 560
    x0 = 750 - (6 * ancho + 5 * sep) / 2
    for i, (k, n, s, b) in enumerate(SERVICIOS):
        x = x0 + i * (ancho + sep)
        L.caja(k, x, y, ancho, 90, n, s, tam=11)
        L.caja(k + "db", x + 15, y + 170, ancho - 30, 70, b.split(" · ")[0], b.split(" · ")[1], tam=11)
        L.flecha(L.punto(k, "aba"), L.punto(k + "db", "arr"))
        L.linea([(800, 150), (800, 470), (x + ancho / 2, 470), (x + ancho / 2, y)])
    L.texto(820, 300, "lb://<servicio>", ha="left")
    L.texto(750, 880, "Llamadas entre servicios: OpenFeign + Circuit Breaker + LoadBalancer (ver Figura 5)", tam=10.5)
    L.guardar("fig01-arquitectura.png")


def recorrido_get():
    L = Lienzo(1400, 760)
    cols = [("cli", "Navegador", ""), ("gw", "ms-gateway-server", ":8080"), ("eu", "ms-eureka-server", ":8761"),
            ("ana", "ms-analisis-service", ":8082 / :8083"), ("db", "MySQL", "ms_analisis")]
    xs = [40, 310, 580, 850, 1120]
    for (k, t, s), x in zip(cols, xs):
        L.caja(k, x, 30, 230, 80, t, s, principal=(k == "gw"))
        L.ax.plot([x + 115, x + 115], [110, 730], color="#bbbbbb", lw=1, linestyle=(0, (2, 3)), zorder=0)
    c = [x + 115 for x in xs]
    pasos = [
        (0, 1, 160, "1. GET http://localhost:8080/api/analisis", False),
        (1, 2, 240, "2. ¿Instancias de ms-analisis-service?", False),
        (2, 1, 310, "3. 10.0.0.5:8082 y 10.0.0.6:8083", True),
        (1, 3, 390, "4. GET /api/analisis (round robin)", False),
        (3, 4, 470, "5. SELECT * FROM analisis", False),
        (4, 3, 540, "6. filas", True),
        (3, 1, 620, "7. 200 OK · JSON", True),
        (1, 0, 700, "8. 200 OK · JSON (+ X-Gateway)", True),
    ]
    for a, b, y, t, p in pasos:
        L.flecha((c[a], y), (c[b], y), t, punteada=p, dy=-16)
    L.guardar("fig02-recorrido-get.png")


def capas_post():
    L = Lienzo(1250, 820)
    cajas = [("cli", "Navegador", "paciente"), ("ctl", "PacienteCitaController", "@RestController"),
             ("srv", "CitaServiceImpl", "@Service"), ("rep", "CitaRepository", "JpaRepository"), ("db", "PostgreSQL", "ms_cita")]
    for i, (k, t, s_) in enumerate(cajas):
        L.caja(k, 330, 20 + i * 160, 360, 90, t, s_, principal=(k == "srv"))
    ida = ["POST /api/paciente/citas  +  JSON", "reservar(req)", "save(cita)", "INSERT INTO cita"]
    vuelta = ["201 Created · CitaDto", "CitaDto", "Cita con id", "id generado"]
    for i in range(4):
        y1, y2 = 20 + i * 160 + 90, 20 + (i + 1) * 160
        L.flecha((450, y1), (450, y2), ida[i], dx=-15, dy=0, ha="right")
        L.flecha((570, y2), (570, y1), vuelta[i], punteada=True, dx=15, dy=0, ha="left")
    L.caja("fe", 850, 340, 360, 90, "OpenFeign", "análisis, usuario y pago", tam=12)
    L.flecha(L.punto("srv", "der"), L.punto("fe", "izq"), "pide datos", dy=-14)
    L.caja("ent", 850, 500, 360, 90, "Cita (@Entity)", "tabla cita · pacienteId, analisisIds", tam=12)
    L.flecha(L.punto("rep", "der"), L.punto("ent", "izq"), "mapea", punteada=True, dy=-14)
    L.guardar("fig03-capas-post.png")


def config_server():
    L = Lienzo(1400, 480)
    L.caja("svc", 30, 70, 290, 100, "ms-cita-service", "name: ms-cita-service · perfil development")
    L.caja("cfg", 470, 70, 300, 100, "ms-config-server", ":7070 · root / 123456", principal=True)
    L.caja("git", 920, 70, 400, 100, "GitHub · ProyectoMS", "carpeta clinica-config (rama main)")
    L.flecha(L.punto("svc", "der", 0.35), L.punto("cfg", "izq", 0.35), "1. ¿mi configuración?", dy=-20)
    L.flecha(L.punto("cfg", "der", 0.35), L.punto("git", "izq", 0.35), "2. git clone / pull", dy=-20)
    L.flecha(L.punto("git", "izq", 0.8), L.punto("cfg", "der", 0.8), "3. archivos yml", punteada=True, dy=20)
    L.flecha(L.punto("cfg", "izq", 0.8), L.punto("svc", "der", 0.8), "4. propiedades", punteada=True, dy=20)
    L.caja("n1", 260, 290, 880, 120, "{spring.application.name}-{perfil}.yml",
           "ms-cita-service + development  →  ms-cita-service-development.yml  (+ application-development.yml común)", tam=13)
    L.guardar("fig04-config-server.png")


def feign():
    L = Lienzo(1500, 880)
    L.caja("cli", 30, 50, 220, 90, "Navegador", "paciente")
    L.caja("gw", 320, 50, 280, 90, "ms-gateway-server", ":8080")
    L.caja("cit", 680, 50, 340, 90, "ms-cita-service", ":8084 · reservar cita")
    L.caja("db", 1100, 50, 230, 90, "PostgreSQL", "ms_cita")
    L.flecha(L.punto("cli", "der"), L.punto("gw", "izq"))
    L.flecha(L.punto("gw", "der"), L.punto("cit", "izq"))
    L.flecha(L.punto("cit", "der"), L.punto("db", "izq"))
    L.caja("cb", 610, 260, 480, 100, "OpenFeign + Circuit Breaker", "Resilience4j vigila cada llamada", principal=True)
    L.flecha(L.punto("cit", "aba"), L.punto("cb", "arr"), "AnalisisFeign.buscarVarios(ids)", dx=12, dy=0, ha="left")
    L.caja("fb", 60, 260, 420, 100, "AnalisisFeignFallback", "«Servicio no disponible» (200)")
    L.flecha(L.punto("cb", "izq"), L.punto("fb", "der"), "si falla", punteada=True, dy=-16)
    L.caja("lb", 640, 490, 420, 100, "Spring Cloud LoadBalancer", "elige instancia vía Eureka")
    L.flecha(L.punto("cb", "aba"), L.punto("lb", "arr"), "lb://ms-analisis-service", dx=12, dy=0, ha="left")
    L.caja("i1", 430, 720, 360, 100, "ms-analisis-service", ":8082 · instancia 1")
    L.caja("i2", 900, 720, 360, 100, "ms-analisis-service", ":8083 · instancia 2")
    L.linea([(800, 590), (800, 655), (610, 655), (610, 720)])
    L.linea([(900, 590), (900, 655), (1080, 655), (1080, 720)])
    L.guardar("fig05-feign-cb-lb.png")


def estados_cb():
    L = Lienzo(1400, 560)
    L.caja("ce", 40, 200, 330, 120, "CERRADO", "las llamadas pasan normal", principal=True)
    L.caja("ab", 1030, 200, 330, 120, "ABIERTO", "responde el fallback al instante")
    L.caja("se", 535, 400, 330, 120, "SEMIABIERTO", "deja pasar 3 llamadas de prueba")
    L.flecha(L.punto("ce", "der", 0.3), L.punto("ab", "izq", 0.3), "≥ 50 % de fallos en las últimas 10 llamadas (mínimo 5)", dy=-20)
    L.linea([L.punto("ab", "aba"), (1195, 460), L.punto("se", "der")], "pasaron 10 s", dx=10, dy=60)
    L.linea([L.punto("se", "izq"), (205, 460), L.punto("ce", "aba")], "las 3 salen bien", dx=-310, dy=-55)
    L.flecha((865, 430), (1080, 320), "alguna falla", punteada=True, dx=40, dy=0)
    L.texto(700, 80, "Una llamada cuenta como fallo si el servicio no responde, da error 5xx o tarda más de 3 s (timeout).", tam=11)
    L.texto(700, 120, "Un 4xx (por ejemplo, 404 o 409) es una respuesta válida y no cuenta como fallo.", tam=11)
    L.guardar("fig06-estados-cb.png")


def arranque():
    L = Lienzo(1500, 300)
    pasos = [("db", "1. Bases de datos", "PostgreSQL · MySQL"), ("cfg", "2. ms-config-server", ":7070"),
             ("eu", "3. ms-eureka-server", ":8761"), ("ms", "4. Microservicios", ":8081 a :8087"),
             ("gw", "5. ms-gateway-server", ":8080"), ("web", "6. web (Caddy)", ":443")]
    for i, (k, t, s) in enumerate(pasos):
        L.caja(k, 20 + i * 245, 90, 210, 100, t, s, principal=(k == "cfg"), tam=11.5)
        if i:
            L.flecha(L.punto(pasos[i - 1][0], "der"), L.punto(k, "izq"))
    L.texto(750, 250, "docker compose espera a que cada uno esté sano (healthcheck) antes de arrancar el siguiente", tam=11)
    L.guardar("fig07-orden-arranque.png")


if __name__ == "__main__":
    for f in (arquitectura, recorrido_get, capas_post, config_server, feign, estados_cb, arranque):
        f()
