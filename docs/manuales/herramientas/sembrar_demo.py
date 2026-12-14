#!/usr/bin/env python3
"""
Carga datos de EJEMPLO en una copia limpia del sistema (proyecto Docker «labdemo»), para tomar
las capturas de los manuales sin mostrar datos de pacientes reales.

Todo es inventado: nombres, DNI, celulares y correos (@ejemplo.pe). Los correos van a Mailpit.

Uso:  python3 docs/manuales/herramientas/sembrar_demo.py
"""
import datetime as dt
import io
import json
import random
import re
import sys
import time

import requests
import urllib3
from PIL import Image, ImageDraw, ImageFont

urllib3.disable_warnings()
H = "https://localhost"
MP = "http://localhost:8025"
ADMIN = ("direccion@labvirgen.pe", "Demo#Lab2026")
CLAVE = "Demo#Lab2026"
SALIDA = __file__.rsplit("/", 1)[0] + "/demo.json"


class Ses:
    """Sesión del navegador: cookies + cabecera CSRF."""

    def __init__(self):
        self.s = requests.Session()
        self.s.verify = False
        self.s.get(H + "/api/auth/me")

    def xsrf(self):
        return {"X-XSRF-TOKEN": self.s.cookies.get("XSRF-TOKEN", "")}

    def __call__(self, metodo, ruta, cuerpo=None, **kw):
        r = self.s.request(metodo, H + "/api" + ruta, json=cuerpo, headers=self.xsrf(), **kw)
        try:
            b = r.json()
        except ValueError:
            b = r.content
        if r.status_code >= 400:
            raise SystemExit(f"{metodo} {ruta} -> {r.status_code} {b}")
        return b

    def login(self, email, clave):
        time.sleep(1.5)
        return self("POST", "/auth/login", {"email": email, "password": clave})


def correo(para, asunto, intentos=20):
    for _ in range(intentos):
        r = requests.get(MP + "/api/v1/search", params={"query": f'to:"{para}"'}).json()
        for m in r.get("messages", []):
            if asunto.lower() in m["Subject"].lower():
                d = requests.get(MP + f"/api/v1/message/{m['ID']}").json()
                t = re.search(r"token=([A-Za-z0-9_\-]{20,})", d["Text"])
                if t:
                    return t.group(1)
        time.sleep(1)
    raise SystemExit(f"No llegó el correo «{asunto}» a {para}")


def qr_ejemplo(texto, color):
    """Imagen tipo tarjeta con un QR de EJEMPLO (no se puede pagar con él)."""
    rnd = random.Random(texto)
    n, m = 29, 8
    img = Image.new("RGB", (n * m + 80, n * m + 150), color)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([30, 30, 30 + n * m + 20, 30 + n * m + 20], 16, fill="white")
    ox = oy = 40
    for y in range(n):
        for x in range(n):
            if rnd.random() < 0.48:
                d.rectangle([ox + x * m, oy + y * m, ox + x * m + m - 1, oy + y * m + m - 1], fill="black")
    for cx, cy in [(0, 0), (n - 7, 0), (0, n - 7)]:
        X, Y = ox + cx * m, oy + cy * m
        d.rectangle([X, Y, X + 7 * m - 1, Y + 7 * m - 1], fill="black")
        d.rectangle([X + m, Y + m, X + 6 * m - 1, Y + 6 * m - 1], fill="white")
        d.rectangle([X + 2 * m, Y + 2 * m, X + 5 * m - 1, Y + 5 * m - 1], fill="black")
    try:
        f = ImageFont.truetype("/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf", 22)
    except OSError:
        f = ImageFont.load_default()
    d.text((img.width / 2, n * m + 95), "QR DE EJEMPLO", fill="white", font=f, anchor="mm")
    d.text((img.width / 2, n * m + 125), texto, fill="white", font=f, anchor="mm")
    b = io.BytesIO()
    img.save(b, "PNG")
    return b.getvalue()


def proximo_habil(desde, n):
    d = desde
    while n > 0 or d.weekday() == 6:
        d += dt.timedelta(days=1)
        if d.weekday() != 6:
            n -= 1
    return d


def main():
    adm = Ses()
    adm.login(*ADMIN)
    print("Administrador conectado")

    # ---------- Medios de pago (datos de ejemplo) ----------
    adm("PUT", "/admin/configuracion/billetera/yape", {"numero": "987654321", "titular": "Laboratorio Virgen de las Nieves"})
    adm("PUT", "/admin/configuracion/billetera/plin", {"numero": "912345678", "titular": "Laboratorio Virgen de las Nieves"})
    for tipo, color in [("yape", "#742284"), ("plin", "#0A7ACC")]:
        etiqueta = "Yape · 987 654 321" if tipo == "yape" else "Plin · 912 345 678"
        r = adm.s.post(H + f"/api/admin/configuracion/billetera/{tipo}/qr", headers=adm.xsrf(),
                       files={"imagen": (f"{tipo}.png", qr_ejemplo(etiqueta, color), "image/png")})
        print("QR", tipo, r.status_code)
    adm("PUT", "/admin/configuracion/transferencia", {"banco": "BCP", "titular": "Laboratorio Virgen de las Nieves S.A.C.",
                                                       "cuenta": "215-98765432-0-11", "cci": "00221519876543201117"})

    # ---------- Personal y médicos ----------
    equipo = [
        dict(rol="PERSONAL", nombres="Rosa Elvira", apellidos="Huanca Paz", dni="41235678", email="rosa.huanca@ejemplo.pe",
             celular="951478236", sexo="F", cargo="Tecnólogo médico", colegiatura="CTMP 12345"),
        dict(rol="PERSONAL", nombres="Luis Alberto", apellidos="Ccama Flores", dni="43567812", email="luis.ccama@ejemplo.pe",
             celular="958123647", sexo="M", cargo="Técnico de laboratorio", colegiatura=None),
        dict(rol="MEDICO", nombres="Jorge Luis", apellidos="Apaza Mendoza", dni="29654781", email="jorge.apaza@ejemplo.pe",
             celular="962147853", sexo="M", cmp="045218", rne="23145", especialidad="Medicina Interna"),
        dict(rol="MEDICO", nombres="Patricia", apellidos="Condori Ramos", dni="40123987", email="patricia.condori@ejemplo.pe",
             celular="973258146", sexo="F", cmp="061234", rne=None, especialidad="Pediatría"),
    ]
    for u in equipo:
        adm("POST", "/admin/usuarios", u)
        t = correo(u["email"], "invitaci")
        Ses()("POST", "/auth/crear-clave", {"token": t, "password": CLAVE})
        print("Equipo:", u["nombres"], u["apellidos"])

    # ---------- Pacientes ----------
    pacientes = [
        ("María José", "Quispe Flores", "72458913", "1994-03-12", "F", "987123456", "maria.quispe@ejemplo.pe"),
        ("Juan Carlos", "Mamani Ccori", "70985214", "1988-07-25", "M", "976543218", "juan.mamani@ejemplo.pe"),
        ("Lucía", "Choque Vilca", "75123698", "2001-11-02", "F", "965874123", "lucia.choque@ejemplo.pe"),
        ("Pedro", "Huanca Rojas", "46871235", "1972-01-30", "M", "954123789", "pedro.huanca@ejemplo.pe"),
        ("Ana Lucía", "Pari Torres", "73214569", "1999-05-18", "F", "943218765", "ana.pari@ejemplo.pe"),
    ]
    ses = {}
    for nom, ape, dni, nac, sx, cel, mail in pacientes:
        p = Ses()
        time.sleep(2)
        p("POST", "/auth/registro", {"nombres": nom, "apellidos": ape, "dni": dni, "fechaNacimiento": nac, "sexo": sx,
                                    "celular": cel, "email": mail, "password": CLAVE, "aceptaTerminos": True})
        p("POST", "/auth/verificar", {"token": correo(mail, "Confirma")})
        p.login(mail, CLAVE)
        ses[mail] = p
        print("Paciente:", nom, ape)

    cat = {a["nombre"]: a["id"] for a in adm("GET", "/analisis")}
    A = lambda *n: [cat[x] for x in n]
    hoy = dt.date.today()
    hora_hoy = max(dt.datetime.now().hour + 2, 9)
    d1, d2, d3 = proximo_habil(hoy, 1), proximo_habil(hoy, 2), proximo_habil(hoy, 3)

    def reservar(mail, analisis, dia, hora, metodo, modalidad="SEDE", direccion=None, orden=False):
        time.sleep(0.6)
        return ses[mail]("POST", "/paciente/citas", {"analisisIds": analisis, "modalidad": modalidad,
                                                    "fechaHora": f"{dia}T{hora}:00", "direccion": direccion,
                                                    "medicoSolicitante": "Dr. Jorge Luis Apaza Mendoza" if orden else None,
                                                    "tieneOrden": orden, "metodoPago": metodo})

    def pagar(mail, cid, metodo, op, banco=None):
        time.sleep(6.5)
        datos = {"metodo": metodo, "operacion": op, "celular": "" if metodo == "TRANSFERENCIA" else "987123456"}
        if banco:
            datos["banco"] = banco
        r = ses[mail].s.post(H + f"/api/paciente/pagos/{cid}", headers=ses[mail].xsrf(),
                             files={k: (None, v) for k, v in datos.items()})
        if r.status_code >= 400:
            raise SystemExit(f"pago {cid} -> {r.status_code} {r.text}")

    M, J, L, P, N = (p[6] for p in pacientes)
    hh = lambda h: f"{h:02d}:00"
    c = {}
    c["publicada1"] = reservar(M, A("Hemograma completo", "Glucosa en ayunas"), d1, "07:00", "YAPE")
    c["publicada2"] = reservar(J, A("Perfil lipídico", "Glucosa en ayunas"), d1, "07:30", "SEDE")
    c["validacion"] = reservar(L, A("Hemograma completo"), d1, "08:00", "PLIN")
    c["analisis"] = reservar(P, A("Perfil tiroideo (TSH, T4 libre)"), d1, "08:30", "SEDE", orden=True)
    c["recibida"] = reservar(N, A("Examen completo de orina"), d1, "09:00", "SEDE")
    c["hoy1"] = reservar(M, A("Proteína C reactiva"), hoy if hora_hoy <= 17 else d2, hh(min(hora_hoy, 17)), "SEDE")
    c["porconfirmar"] = reservar(J, A("Hemoglobina glicosilada (HbA1c)"), d2, "07:30", "YAPE")
    c["transfer"] = reservar(L, A("Perfil hepático", "Grupo sanguíneo y factor Rh"), d2, "08:00", "TRANSFERENCIA")
    c["domicilio"] = reservar(P, A("Glucosa en ayunas"), d3, "07:00", "SEDE", "DOMICILIO", "Jr. Los Incas 318, frente al parque Pino")
    c["cancelar"] = reservar(N, A("Vitamina D") if "Vitamina D" in cat else A("Proteína C reactiva"), d3, "10:00", "SEDE")
    ses[N]("PATCH", f"/paciente/citas/{c['cancelar']['id']}/cancelar")

    pagar(M, c["publicada1"]["id"], "YAPE", "84512369")
    pagar(L, c["validacion"]["id"], "PLIN", "551247896")
    pagar(J, c["porconfirmar"]["id"], "YAPE", "73215984")
    pagar(L, c["transfer"]["id"], "TRANSFERENCIA", "OP4521789", "Interbank")
    print("Citas y pagos creados")

    rosa, luis = Ses(), Ses()
    rosa.login("rosa.huanca@ejemplo.pe", CLAVE)
    luis.login("luis.ccama@ejemplo.pe", CLAVE)
    for k in ("publicada1", "validacion"):
        rosa("POST", f"/personal/pagos/{c[k]['id']}/revision", {"aprobar": True, "motivo": None})

    def recibir(k, sede=False):
        luis("PATCH", f"/personal/citas/{c[k]['id']}/estado", {"estado": "RECIBIDA", "nota": "Muestra en buen estado", "cobroEnSede": sede})

    def analizar(k):
        luis("PATCH", f"/personal/citas/{c[k]['id']}/estado", {"estado": "EN_ANALISIS", "nota": None, "cobroEnSede": False})

    jorge = next(m["id"] for m in rosa("GET", "/personal/medicos") if "Apaza" in m["nombre"])

    def cargar(k, ajuste=None, obs="Muestra adecuada"):
        pl = luis("GET", f"/personal/citas/{c[k]['id']}/plantilla")
        items = []
        for g in pl["grupos"]:
            for p in g["parametros"]:
                lo, hi = p.get("refMin"), p.get("refMax")
                v = round((float(lo) + float(hi)) / 2, 2) if lo is not None and hi is not None else (float(hi) * 0.8 if hi else 1)
                if ajuste and p["prueba"] in ajuste:
                    v = ajuste[p["prueba"]]
                items.append({"prueba": p["prueba"], "valor": v, "unidad": p["unidad"] or "-", "refMin": lo, "refMax": hi})
        luis("PUT", f"/personal/citas/{c[k]['id']}/resultado", {"items": items, "observacion": obs})

    for k, sede in [("publicada1", False), ("publicada2", True), ("validacion", False), ("analisis", True), ("recibida", True)]:
        recibir(k, sede)
    for k in ("publicada1", "publicada2", "validacion", "analisis"):
        analizar(k)
    rosa("PATCH", f"/personal/citas/{c['publicada1']['id']}/medico", {"medicoId": jorge})
    rosa("PATCH", f"/personal/citas/{c['publicada2']['id']}/medico", {"medicoId": jorge})
    cargar("publicada1", {"Hemoglobina": 11.2, "Glucosa": 112})
    cargar("publicada2", {"Colesterol total": 238, "Triglicéridos": 182})
    cargar("validacion")
    rosa("POST", f"/personal/citas/{c['publicada1']['id']}/validar")
    rosa("POST", f"/personal/citas/{c['publicada2']['id']}/validar")
    print("Resultados cargados y validados")

    json.dump({"citas": {k: {"id": v["id"], "codigo": v.get("codigo")} for k, v in c.items()},
               "pacientes": [p[6] for p in pacientes], "clave": CLAVE, "admin": ADMIN[0]},
              open(SALIDA, "w"), ensure_ascii=False, indent=2)
    print("Listo:", SALIDA)


if __name__ == "__main__":
    sys.exit(main())
