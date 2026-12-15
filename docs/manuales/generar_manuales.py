#!/usr/bin/env python3
"""
Genera los tres manuales del portal LabVirgen (instalación, configuración y uso) en Word y PDF.

    python3 docs/manuales/generar_manuales.py

Usa las capturas reales de docs/manuales/capturas/ (tomadas con herramientas/capturar.mjs sobre una
copia del sistema con datos de ejemplo) y las salidas reales de comandos guardadas en docs/manuales/terminal/.
El índice se arma en dos pasadas: primero se convierte a PDF para saber en qué página cae cada título.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parent
CAP = R / "capturas"
TERM = R / "terminal"
TIMG = R / "capturas" / "terminal"
FIG = R.parent / "figuras"

# ---------------------------------------------------------------- Portada (completar)
DATOS = {
    "facultad": "FACULTAD DE CIENCIAS DE LA INGENIERÍA",
    "escuela": "ESCUELA PROFESIONAL DE SOFTWARE Y SISTEMAS",
    "titulo_trabajo": "LabVirgen: aplicativo web y móvil con arquitectura de microservicios para el Laboratorio Clínico Virgen de las Nieves",
    "curso": "Gestión de Tecnologías de Información",
    "docente": "Roel Dante Gomez Apaza",
    # Nombres y apellidos, ordenados alfabéticamente por apellido paterno
    "integrantes": [n for _, n in sorted([
        ("Chipana Masco", "Jhon Alex Chipana Masco"),
        ("Iquise Vargas", "Alex Sandro Iquise Vargas"),
        ("Ticacala Mamani", "Julio Smith Ticacala Mamani"),
        ("Ttito Aroquipa", "Yoni Boris Ttito Aroquipa"),
    ])],
    "ciclo": "VI",
    "fecha": "14 de diciembre de 2026",
    "anio": "2026",
}
WEB = "https://labvirgen.northcentralus.cloudapp.azure.com"
GIT = "https://github.com/julioticacala53-web/laboratorio-virgen-de-las-nieves"
RAMA = "microservicios"
VERSION = "Versión 1.0 · diciembre de 2026"

FUENTE = "Times New Roman"
MONO = "Courier New"


# ================================================================ Imágenes de terminal
def _fuente_mono(tam):
    for f in ["/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
              str(Path.home() / ".local/share/fonts/JetBrainsMonoNerdFontMono-Regular.ttf")]:
        if Path(f).exists():
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def terminal_png(nombre, titulo_ventana, ancho_col=110, recorte=None):
    """Convierte la salida real guardada en terminal/<nombre>.txt en una imagen con aspecto de terminal."""
    texto = (TERM / f"{nombre}.txt").read_text().rstrip("\n").replace("\t", "    ")
    lineas = []
    for l in texto.splitlines():
        if recorte:
            l = l[:recorte]
        while len(l) > ancho_col:
            lineas.append(l[:ancho_col]); l = "  " + l[ancho_col:]
        lineas.append(l)
    f = _fuente_mono(26); fb = _fuente_mono(22)
    cw = f.getbbox("M")[2]; lh = 36
    W = max(900, min(ancho_col, max(len(l) for l in lineas)) * cw + 60)
    H = 64 + lh * len(lineas) + 34
    im = Image.new("RGB", (W, H), "#1E2227")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 46], fill="#30353B")
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        d.ellipse([18 + i * 28, 15, 34 + i * 28, 31], fill=c)
    tw = d.textlength(titulo_ventana, font=fb)
    d.text(((W - tw) / 2, 11), titulo_ventana, font=fb, fill="#C9CDD1")
    y = 64
    for l in lineas:
        if l.startswith("$ "):
            d.text((30, y), "$", font=f, fill="#7FD962")
            d.text((30 + cw * 2, y), l[2:], font=f, fill="#FFFFFF")
        elif l.startswith("julio@"):
            d.text((30, y), l, font=f, fill="#7FD962")
        else:
            col = "#E6E6E6"
            if re.search(r"Allow|running|Started|healthy|Up |listo|Enabled|HTTP/2 200|Respaldo creado", l):
                col = "#B5E8A6"
            d.text((30, y), l, font=f, fill=col)
        y += lh
    TIMG.mkdir(parents=True, exist_ok=True)
    ruta = TIMG / f"{nombre}.png"
    im.save(ruta)
    return ruta


# ================================================================ Ayudas de Word
def _borde(celda_o_tabla, tipo="single", sz=6, color="000000", lados=("top", "left", "bottom", "right", "insideH", "insideV")):
    el = celda_o_tabla._tbl if hasattr(celda_o_tabla, "_tbl") else celda_o_tabla._tc
    pr = el.tblPr if hasattr(el, "tblPr") else el.get_or_add_tcPr()
    nombre = "w:tblBorders" if hasattr(el, "tblPr") else "w:tcBorders"
    b = OxmlElement(nombre)
    for lado in lados:
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:val"), tipo); e.set(qn("w:sz"), str(sz)); e.set(qn("w:space"), "0"); e.set(qn("w:color"), color)
        b.append(e)
    pr.append(b)


def _sombra(celda, color):
    tcPr = celda._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color)
    tcPr.append(s)


def _margenes_celda(tabla, arriba=50, lados=90):
    tblPr = tabla._tbl.tblPr
    m = OxmlElement("w:tblCellMar")
    for lado, v in (("top", arriba), ("left", lados), ("bottom", arriba), ("right", lados)):
        e = OxmlElement(f"w:{lado}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
    tblPr.append(m)


def _ancho_total(tabla):
    tblPr = tabla._tbl.tblPr
    w = OxmlElement("w:tblW"); w.set(qn("w:w"), "5000"); w.set(qn("w:type"), "pct")
    for e in tblPr.findall(qn("w:tblW")):
        tblPr.remove(e)
    tblPr.append(w)


def _repetir_cabecera(fila):
    trPr = fila._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)


def _no_partir(fila):
    trPr = fila._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); trPr.append(e)


def _anchos(tabla, anchos, ajustar=True):
    """Fija el ancho de cada columna (Word y LibreOffice respetan tblGrid + diseño fijo)."""
    if ajustar:
        total = sum(anchos); anchos = [a * 17 / total for a in anchos]
    else:
        w = OxmlElement("w:tblW"); w.set(qn("w:w"), str(int(sum(anchos) * 567))); w.set(qn("w:type"), "dxa")
        for e in tabla._tbl.tblPr.findall(qn("w:tblW")):
            tabla._tbl.tblPr.remove(e)
        tabla._tbl.tblPr.append(w)
    tblPr = tabla._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    grid = tabla._tbl.tblGrid
    for j, g in enumerate(grid.findall(qn("w:gridCol"))):
        g.set(qn("w:w"), str(int(anchos[j] * 567)))
    for fila in tabla.rows:
        for j, a in enumerate(anchos):
            fila.cells[j].width = Cm(a)


def _campo(parrafo, instr):
    r = parrafo.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin"); r._r.append(a)
    t = OxmlElement("w:instrText"); t.set(qn("xml:space"), "preserve"); t.text = instr; r._r.append(t)
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "end"); r._r.append(b)
    return r


def _con_siguiente(p):
    p.paragraph_format.keep_with_next = True


class Manual:
    def __init__(self, titulo, descripcion, archivo):
        self.titulo, self.descripcion, self.archivo = titulo, descripcion, archivo
        self.paginas = {}
        self.reiniciar()

    def reiniciar(self):
        self.doc = Document()
        self.n1 = self.n2 = self.n3 = 0
        self.nfig = self.ntab = self.npaso = 0
        self.toc = []
        self._estilos()

    # ---------------------------------------------------------- estilos y página
    def _estilos(self):
        d = self.doc
        s = d.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
            setattr(s, lado, Cm(2))
        st = d.styles["Normal"]
        st.font.name = FUENTE; st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
        st.paragraph_format.space_after = Pt(5)
        st.paragraph_format.line_spacing = 1.25
        for nombre, tam in (("Heading 1", 15), ("Heading 2", 13), ("Heading 3", 12)):
            h = d.styles[nombre]
            h.font.name = FUENTE; h.font.size = Pt(tam); h.font.bold = True; h.font.italic = False
            h.font.color.rgb = RGBColor(0, 0, 0)
            rf = h.element.rPr.rFonts
            for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(k), FUENTE)
            for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                if rf.get(qn(k)) is not None:
                    del rf.attrib[qn(k)]
            h.paragraph_format.space_before = Pt(14 if nombre == "Heading 1" else 10)
            h.paragraph_format.space_after = Pt(6)
            h.paragraph_format.keep_with_next = True
        # pie de página
        pie = s.footer.paragraphs[0]
        r = pie.add_run("pág. "); r.font.size = Pt(10); r.font.name = FUENTE
        _campo(pie, "PAGE").font.size = Pt(10)
        r = pie.add_run(f"\t\t{self.titulo} — LabVirgen"); r.font.size = Pt(10); r.italic = True
        s.different_first_page_header_footer = True

    # ---------------------------------------------------------- texto
    def _runs(self, p, texto, tam=None):
        """Admite **negrita** y `código` dentro del texto."""
        for parte in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", texto):
            if not parte:
                continue
            if parte.startswith("**"):
                r = p.add_run(parte[2:-2]); r.bold = True
            elif parte.startswith("`"):
                r = p.add_run(parte[1:-1]); r.font.name = MONO; r.font.size = Pt(10.5)
            else:
                r = p.add_run(parte)
            if tam and not parte.startswith("`"):
                r.font.size = Pt(tam)
        return p

    def p(self, texto, centro=False):
        p = self._runs(self.doc.add_paragraph(), texto)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    def h1(self, texto, salto=True):
        if salto and self.n1 > 0:
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        self.n1 += 1; self.n2 = 0; self.n3 = 0
        t = f"{self.n1}. {texto.upper()}"
        self.doc.add_heading(t, level=1); self.toc.append((1, t))
        if self.n1 == 1:
            self.tabla("Enlaces del proyecto", ["Recurso", "Dirección"], [
                ("Aplicativo web y móvil (en la nube)", WEB),
                ("Código fuente (GitHub)", f"{GIT} — rama `{RAMA}`"),
                ("Versión del documento", VERSION),
            ], [5, 12], tam=10)

    def h2(self, texto):
        self.n2 += 1; self.n3 = 0; self.npaso = 0
        t = f"{self.n1}.{self.n2}. {texto}"
        self.doc.add_heading(t, level=2); self.toc.append((2, t))

    def h3(self, texto):
        self.n3 += 1; self.npaso = 0
        t = f"{self.n1}.{self.n2}.{self.n3}. {texto}"
        self.doc.add_heading(t, level=3); self.toc.append((3, t))

    def paso(self, texto):
        self.npaso += 1
        p = self.doc.add_paragraph()
        r = p.add_run(f"Paso {self.npaso}. "); r.bold = True
        self._runs(p, texto)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(5)
        return p

    def vinetas(self, items, estilo="List Bullet"):
        for it in items:
            p = self._runs(self.doc.add_paragraph(style=estilo), it)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(2)

    def numerada(self, items):
        self.vinetas(items, "List Number")

    def codigo(self, texto):
        t = self.doc.add_table(rows=1, cols=1)
        _ancho_total(t); _borde(t, sz=4, color="999999"); _margenes_celda(t, 80, 140)
        c = t.rows[0].cells[0]; _sombra(c, "F2F2F2"); _no_partir(t.rows[0])
        c.paragraphs[0].text = ""
        for i, l in enumerate(texto.strip("\n").splitlines()):
            p = c.paragraphs[0] if i == 0 else c.add_paragraph()
            p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
            r = p.add_run(l if l else " "); r.font.name = MONO; r.font.size = Pt(9.5)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def nota(self, titulo, texto):
        t = self.doc.add_table(rows=1, cols=1)
        _ancho_total(t); _borde(t, tipo="double", sz=6); _margenes_celda(t, 80, 140); _no_partir(t.rows[0])
        c = t.rows[0].cells[0]
        p = c.paragraphs[0]; r = p.add_run(titulo); r.bold = True
        for parrafo in texto.split("\n"):
            q = self._runs(c.add_paragraph(), parrafo); q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            q.paragraph_format.space_after = Pt(2)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---------------------------------------------------------- tablas
    def tabla(self, titulo, cab, filas, anchos=None, tam=10.5):
        self.ntab += 1
        p = self.doc.add_paragraph(); r = p.add_run(f"Tabla {self.ntab}. "); r.bold = True; r.font.size = Pt(11)
        r = p.add_run(titulo); r.bold = True; r.font.size = Pt(11); _con_siguiente(p)
        p.paragraph_format.space_after = Pt(3)
        self._tabla_cuerpo(cab, filas, anchos, tam)

    def _tabla_cuerpo(self, cab, filas, anchos, tam):
        t = self.doc.add_table(rows=1 + len(filas), cols=len(cab))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        _ancho_total(t); _borde(t); _margenes_celda(t)
        for j, c in enumerate(cab):
            cel = t.rows[0].cells[j]; _sombra(cel, "E6E6E6")
            q = cel.paragraphs[0]; q.paragraph_format.space_after = Pt(0)
            r = q.add_run(c); r.bold = True; r.font.size = Pt(tam)
        _repetir_cabecera(t.rows[0])
        for i, fila in enumerate(filas, 1):
            _no_partir(t.rows[i])
            for j, v in enumerate(fila):
                q = t.rows[i].cells[j].paragraphs[0]; q.paragraph_format.space_after = Pt(0)
                q.paragraph_format.line_spacing = 1.1
                self._runs(q, str(v), tam)
        _anchos(t, anchos or [17 / len(cab)] * len(cab))
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---------------------------------------------------------- figuras
    def figura(self, imagenes, titulo, elementos=None, ancho=16.5, alto_max=19.5):
        if isinstance(imagenes, (str, Path)):
            imagenes = [imagenes]
        rutas = [x if isinstance(x, Path) else CAP / x for x in imagenes]
        self.nfig += 1
        if len(rutas) == 1:
            w, h = Image.open(rutas[0]).size
            a = min(ancho, alto_max * w / h)
            p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; _con_siguiente(p)
            p.paragraph_format.space_after = Pt(2)
            p.add_run().add_picture(str(rutas[0]), width=Cm(a))
        else:  # varias imágenes lado a lado (capturas del celular)
            t = self.doc.add_table(rows=1, cols=len(rutas)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
            _no_partir(t.rows[0])
            cada = ancho / len(rutas) - 0.4
            for j, ruta in enumerate(rutas):
                w, h = Image.open(ruta).size
                a = min(cada, alto_max * w / h)
                q = t.rows[0].cells[j].paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.CENTER
                q.add_run().add_picture(str(ruta), width=Cm(a))
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(f"Figura {self.nfig}. "); r.bold = True; r.font.size = Pt(11)
        r = p.add_run(titulo); r.bold = True; r.font.size = Pt(11)
        p.paragraph_format.space_after = Pt(8)
        if elementos:
            _con_siguiente(p)
            q = self.doc.add_paragraph(); r = q.add_run(f"Elementos señalados en la Figura {self.nfig}"); r.bold = True
            r.font.size = Pt(11); _con_siguiente(q); q.paragraph_format.space_after = Pt(3)
            self._tabla_cuerpo(["N.°", "Elemento", "Para qué sirve"], [(str(i), a, b) for i, (a, b) in enumerate(elementos, 1)],
                               [1.3, 4.5, 11.2], 10.5)

    def terminal(self, nombre, titulo, ventana="julio@pc: ~/clinica", elementos=None, recorte=None):
        img = terminal_png(nombre, ventana, recorte=recorte)
        self.figura(img, titulo, elementos, ancho=min(16.5, Image.open(img).size[0] / 105), alto_max=12)

    # ---------------------------------------------------------- portada e índice
    def portada(self):
        """Carátula con el formato de los informes del grupo (UNAJ): todo centrado, Times New Roman."""
        d = self.doc
        def linea(partes, tam=12, antes=0, despues=4):
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(antes); p.paragraph_format.space_after = Pt(despues)
            p.paragraph_format.line_spacing = 1.5
            for texto, negrita in ([(partes, True)] if isinstance(partes, str) else partes):
                r = p.add_run(texto); r.bold = negrita; r.font.size = Pt(tam)
            return p
        linea("UNIVERSIDAD NACIONAL DE JULIACA", 16, antes=14, despues=2)
        linea(DATOS["facultad"], 14, despues=2)
        linea(DATOS["escuela"], 14, despues=18)
        logo = R / "recursos" / "logo_unaj_3d.png"
        if logo.exists():
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(30)
            p.paragraph_format.space_before = Pt(10)
            p.add_run().add_picture(str(logo), width=Cm(9))
        linea(f"PROYECTO FINAL – {self.titulo.upper()}", 14, despues=2)
        linea([("TÍTULO DEL TRABAJO: ", True), (DATOS["titulo_trabajo"], True)], 14, despues=10)
        linea([("ASIGNATURA: ", True), (DATOS["curso"], False)], 12, despues=2)
        linea([("DOCENTE: ", True), (DATOS["docente"], False)], 12, despues=2)
        linea(f"CICLO: {DATOS['ciclo']}", 12, despues=2)
        linea("INTEGRANTES:", 12, despues=2)
        for i, n in enumerate(DATOS["integrantes"], 1):
            linea([(f"{i}.  {n}", False)], 12, despues=0)
        linea([("FECHA: ", True), (DATOS["fecha"], False)], 12, antes=12, despues=30)
        linea("JULIACA – PERÚ", 12, despues=0)
        linea(DATOS["anio"], 12)
        d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def indice_lugar(self):
        self._indice_p = self.doc.add_paragraph()   # marcador donde va el índice
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def _escribir_indice(self):
        ancla = self._indice_p
        def antes(par):
            ancla._p.addprevious(par._p)
        t = self.doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = t.add_run("ÍNDICE"); r.bold = True; r.font.size = Pt(15); antes(t)
        for nivel, texto in self.toc:
            if nivel > 2:
                continue
            p = self.doc.add_paragraph()
            p.paragraph_format.tab_stops.add_tab_stop(Cm(17), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            p.paragraph_format.left_indent = Cm(0 if nivel == 1 else 0.8)
            p.paragraph_format.space_after = Pt(1 if nivel == 2 else 3)
            p.paragraph_format.space_before = Pt(5 if nivel == 1 else 0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(texto); r.bold = nivel == 1; r.font.size = Pt(11.5 if nivel == 1 else 11)
            r = p.add_run(f"\t{self.paginas.get(texto, '')}"); r.font.size = Pt(11)
            antes(p)

    # ---------------------------------------------------------- guardar (dos pasadas)
    def guardar(self, construir):
        destino = R / f"{self.archivo}.docx"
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
                            "--outdir", str(R), str(docx)], check=True, capture_output=True, timeout=300)
        return R / f"{self.archivo}.pdf"

    def _num_paginas(self, pdf):
        out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        return int(re.search(r"Pages:\s+(\d+)", out).group(1))

    def _leer_paginas(self, pdf):
        n = self._num_paginas(pdf)
        texto_pag = []
        for i in range(1, n + 1):
            t = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
            texto_pag.append(re.sub(r"\s+", " ", t))
        self.paginas = {}
        desde = 3  # después de la portada y el índice
        for _, titulo in self.toc:
            clave = re.sub(r"\s+", " ", titulo)[:60]
            for i in range(desde, n + 1):
                if clave in texto_pag[i - 1]:
                    self.paginas[titulo] = i; desde = i
                    break


# ================================================================ Contenido compartido
ARQ_FILAS = [
    ("web (Caddy)", "80 / 443", "Sirve la página (React) con HTTPS y envía las llamadas /api al Gateway."),
    ("ms-config-server", "7070", "Entrega la configuración de cada servicio leída de GitHub (repositorio ProyectoMS)."),
    ("ms-eureka-server", "8761", "Guía de servicios: cada microservicio se registra aquí y los demás lo encuentran."),
    ("ms-gateway-server", "8080", "Puerta de entrada única de la API: enruta cada /api/... al microservicio correcto."),
    ("ms-usuario-service", "8081", "Cuentas, inicio de sesión, roles, invitaciones y correos de confirmación."),
    ("ms-analisis-service (×2)", "8082 / 8083", "Catálogo de análisis y chat de ayuda. Dos instancias para el balanceo de carga."),
    ("ms-cita-service", "8084", "Reservas, agenda, seguimiento de la muestra y médicos asignados."),
    ("ms-pago-service", "8085", "Pagos con Yape, Plin, transferencia o en sede, y su verificación."),
    ("ms-resultado-service", "8086", "Carga y validación de resultados, informe PDF con código QR y verificación pública."),
    ("ms-auditoria-service", "8087", "Registro inmutable (encadenado con SHA-256) de todas las acciones importantes."),
    ("postgres / mysql", "5432 / 3306", "Bases de datos: 4 en PostgreSQL y 2 en MySQL, una por microservicio."),
    ("mailpit", "8025", "Bandeja de correo de pruebas (solo en la instalación local)."),
]


# ================================================================ MANUAL DE INSTALACIÓN
def manual_instalacion(m):
    m.portada(); m.indice_lugar()

    m.h1("Introducción", salto=False)
    m.p("Este manual explica, paso a paso y con capturas reales, cómo poner en funcionamiento el aplicativo **LabVirgen** del "
        "Laboratorio Clínico Virgen de las Nieves. El aplicativo funciona en la **web** (cualquier navegador) y en el **celular** "
        "como aplicación instalable, y está construido con una **arquitectura de microservicios** (Spring Boot y Spring Cloud) "
        "que se ejecuta en contenedores Docker.")
    m.p("Hay tres formas de usarlo o instalarlo. Elige la que necesitas:")
    m.tabla("Formas de instalar o usar el aplicativo", ["Forma", "Para quién", "Qué necesitas", "Capítulo"], [
        ("A. Usarlo en la web o instalarlo en el celular", "Pacientes, personal, médicos y visitantes", "Solo un navegador e internet", "3 y 4"),
        ("B. Instalarlo en una computadora", "Desarrolladores y evaluación técnica", "Docker y Git (Windows, Linux o macOS)", "5"),
        ("C. Publicarlo en la nube (Microsoft Azure)", "Administrador del sistema", "Cuenta de Azure y la llave SSH", "6"),
    ], [5, 4.3, 4.7, 3])
    m.nota("Sobre las capturas", "Todas las imágenes de este manual son capturas reales del sistema funcionando. Las pantallas del "
           "aplicativo se tomaron en una copia del sistema con **datos de ejemplo** (pacientes ficticios) para no mostrar información "
           "real de pacientes. Las figuras con fondo negro son las **salidas reales** de los comandos ejecutados en la computadora y "
           "en el servidor de Azure, presentadas como ventana de terminal.")

    m.h1("Arquitectura del aplicativo")
    m.p("El sistema está dividido en **6 microservicios** de negocio y **3 servicios de infraestructura**. Cada microservicio "
        "tiene su propia base de datos y se comunica con los demás mediante **OpenFeign**, con **Circuit Breaker** (Resilience4j) "
        "para que la caída de uno no tumbe a los demás y **LoadBalancer** para repartir la carga entre instancias.")
    m.figura(FIG / "fig01-arquitectura.png", "Arquitectura de microservicios de LabVirgen")
    m.tabla("Contenedores que forman el sistema", ["Contenedor", "Puerto", "Función"], ARQ_FILAS, [4.6, 2.4, 10])
    m.figura(FIG / "fig07-orden-arranque.png", "Orden de arranque de los servicios")
    m.p("El orden importa: primero arrancan las bases de datos, luego el **Config Server** (configuración), después **Eureka** "
        "(registro de servicios) y al final el **Gateway** y los microservicios. Docker Compose respeta este orden automáticamente.")

    m.h1("Forma A: usar el aplicativo en la web")
    m.p(f"El aplicativo ya está publicado en la nube y funciona las 24 horas. No hay que instalar nada: basta con abrir la dirección en "
        f"cualquier navegador (Chrome, Edge, Firefox o Safari) desde una computadora, tablet o celular.")
    m.codigo(WEB)
    m.paso(f"Abre el navegador y escribe la dirección `{WEB}` en la barra de direcciones.")
    m.paso("Verifica que aparece el **candado** junto a la dirección: indica que la conexión es segura (HTTPS).")
    m.paso("Se muestra la página de inicio del laboratorio, como en las figuras siguientes.")
    m.figura("nube_inicio.png", "Página de inicio publicada en Microsoft Azure")
    m.figura("pub_inicio.png", "Partes de la página de inicio", [
        ("Logo LabVirgen", "Vuelve a la página de inicio desde cualquier lugar."),
        ("Menú principal", "Lleva a Análisis, Proceso, Compromiso y Verificar informe."),
        ("Instalar app", "Instala el aplicativo en la computadora o en el celular (capítulo 4)."),
        ("Ingresar", "Abre el inicio de sesión para pacientes, personal, médicos y administrador."),
        ("Reservar", "Lleva directo a reservar una cita de análisis."),
        ("Reservar análisis", "Botón principal para empezar una reserva."),
        ("Ver el proceso", "Explica cómo funciona: de la toma de muestra al informe con QR."),
        ("¿Dudas?", "Abre el asistente de chat que responde preguntas frecuentes."),
    ])

    m.h1("Forma A: instalar la aplicación móvil")
    m.p("LabVirgen es una **aplicación web progresiva (PWA)**: se instala en el celular desde el navegador, aparece con su propio "
        "ícono en la pantalla de inicio y se abre a pantalla completa como cualquier aplicación. Usa los mismos datos que la "
        "web y se actualiza sola, por lo que no hace falta descargar nada de una tienda de aplicaciones.")
    m.tabla("Requisitos para instalar la app", ["Dispositivo", "Navegador", "Requisito"], [
        ("Celular Android", "Google Chrome, Edge o Samsung Internet", "Android 8 o superior, conexión a internet"),
        ("iPhone o iPad", "Safari", "iOS 16.4 o superior"),
        ("Computadora", "Google Chrome o Microsoft Edge", "Windows, Linux o macOS"),
    ], [4, 6.5, 6.5])

    m.h2("En un celular Android")
    m.paso(f"Abre **Google Chrome** en el celular y entra a `{WEB}`.")
    m.paso("Toca el botón de **menú** (las tres rayas, arriba a la derecha).")
    m.paso("Toca el botón rojo **«Instalar la app en mi celular»**.")
    m.figura(["mov_inicio.png", "mov_menu.png"], "Instalación desde el menú del celular", [
        ("Botón de menú", "Abre el menú del sitio en el celular."),
        ("Instalar la app en mi celular", "Muestra la ventana del navegador para instalar LabVirgen."),
    ], alto_max=13)
    m.paso("En la ventana que aparece, toca **Instalar**. El ícono de LabVirgen se agrega a la pantalla de inicio.")
    m.paso("Abre la app desde ese ícono. Se abre a pantalla completa, sin la barra del navegador.")
    m.nota("Si no aparece el botón", "Algunos navegadores no avisan que la página se puede instalar. En ese caso, en Chrome toca "
           "los tres puntos (⋮) y elige **«Agregar a la pantalla principal»** o **«Instalar aplicación»**.")

    m.h2("En un iPhone o iPad")
    m.p("En iPhone la instalación se hace desde **Safari**. Al tocar «Instalar la app en mi celular», el aplicativo muestra las "
        "instrucciones para hacerlo:")
    m.figura("mov_iphone.png", "Instrucciones de instalación en iPhone", alto_max=13)
    m.paso(f"Abre **Safari** y entra a `{WEB}`.")
    m.paso("Toca el botón **Compartir** (el cuadrado con una flecha hacia arriba) en la barra inferior.")
    m.paso("Elige **«Agregar a inicio»** y luego **Agregar**.")
    m.paso("Abre LabVirgen desde el nuevo ícono de la pantalla de inicio.")

    m.h2("En una computadora")
    m.paso(f"Abre `{WEB}` en **Google Chrome** o **Microsoft Edge**.")
    m.paso("Haz clic en **Instalar app** (arriba, junto a «Ingresar»; elemento 3 de la figura «Partes de la página de inicio») o en el ícono de instalar de la barra de direcciones.")
    m.paso("Confirma con **Instalar**. LabVirgen se abre en su propia ventana y queda en el menú de inicio del sistema.")

    m.h2("Cómo se ve la app en el celular")
    m.figura(["mov_panel.png", "mov_reservar.png", "mov_informe.png"], "Panel del paciente, reserva e informe en el celular", [
        ("Barra inferior", "Cambia entre Inicio, Reservar y Mi cuenta con el pulgar."),
    ], alto_max=12)
    m.p("Si el celular se queda sin internet, la app muestra un aviso en lugar de una página en blanco. Al volver la conexión, "
        "basta con tocar **Reintentar**.")
    m.figura(["mov_pagar.png", "mov_offline.png"], "Pago en línea y aviso sin conexión", alto_max=12)

    # ------------------------------------------------------------ Forma B
    m.h1("Forma B: instalación en una computadora")
    m.p("Esta forma levanta el sistema completo (los 14 contenedores) en tu propia computadora. Sirve para revisar el código, "
        "hacer pruebas o mostrar los servicios internos (Eureka, Swagger, Config Server).")
    m.h2("Requisitos")
    m.tabla("Requisitos de la computadora", ["Elemento", "Mínimo", "Recomendado"], [
        ("Sistema operativo", "Windows 10/11, Linux o macOS", "Linux (Fedora/Ubuntu) o Windows 11 con WSL 2"),
        ("Memoria RAM", "8 GB", "16 GB (los 14 contenedores usan unos 4 GB)"),
        ("Disco libre", "10 GB", "20 GB"),
        ("Docker", "Docker Engine 24 o Docker Desktop", "Docker 29 con Docker Compose v2"),
        ("Git", "Cualquier versión reciente", "Git 2.40 o superior"),
        ("Internet", "Para descargar dependencias la primera vez", "—"),
    ], [4, 6, 7])

    m.h2("Instalar Docker y Git")
    m.p("**En Windows:** descarga e instala **Docker Desktop** desde docker.com (activa la opción «Use WSL 2») y **Git for Windows** "
        "desde git-scm.com. Reinicia la computadora y abre Docker Desktop hasta que diga «Engine running».")
    m.p("**En Linux (Fedora):**")
    m.codigo("sudo dnf install -y git docker docker-compose-plugin\nsudo systemctl enable --now docker\nsudo usermod -aG docker $USER     # cierra sesión y vuelve a entrar")
    m.p("**En Linux (Ubuntu o Debian):**")
    m.codigo("sudo apt update && sudo apt install -y git curl\ncurl -fsSL https://get.docker.com | sudo sh\nsudo usermod -aG docker $USER     # cierra sesión y vuelve a entrar")
    m.paso("Comprueba que todo quedó instalado:")
    m.terminal("versiones", "Versiones de Git y Docker instaladas")

    m.h2("Descargar el código fuente")
    m.p(f"El código está en GitHub, en la rama **{RAMA}**. Clónalo con:")
    m.codigo(f"git clone --branch {RAMA} {GIT}.git\ncd laboratorio-virgen-de-las-nieves")
    m.terminal("git_clone", "Descarga del código fuente con git clone")
    m.tabla("Carpetas del proyecto", ["Carpeta o archivo", "Contenido"], [
        ("infraestructura/", "ms-config-server, ms-eureka-server y ms-gateway-server."),
        ("microservicios/", "Los 6 microservicios (usuario, analisis, cita, pago, resultado, auditoria)."),
        ("frontend/", "Aplicativo web y móvil (React + Vite) y la configuración de Caddy."),
        ("bd/", "Scripts que crean las 6 bases de datos."),
        ("scripts/", "Instalación en la VM, actualización, respaldo y configuración del correo."),
        ("docs/", "Documentación, manuales y figuras."),
        ("docker-compose.yml", "Define y conecta los 14 contenedores."),
        (".env.example", "Plantilla de configuración (claves, dominio, correo)."),
    ], [5, 12])

    m.h2("Crear el archivo de configuración .env")
    m.paso("Copia la plantilla: `cp .env.example .env` (en Windows: `copy .env.example .env`).")
    m.paso("Genera claves seguras para `DB_PASSWORD`, `JWT_SECRET` y `CLAVE_INTERNA`:")
    m.terminal("env_claves", "Generación de claves seguras con openssl (ejemplo)")
    m.paso("Abre `.env` con un editor de texto y pega esas claves. Para usarlo en tu computadora deja `SITE_ADDRESS=localhost` y "
           "`APP_URL=https://localhost`, y escribe tu correo en `ADMIN_EMAIL` y una contraseña en `ADMIN_PASSWORD`.")
    m.nota("Importante", "El archivo `.env` contiene contraseñas: **nunca** se sube a GitHub (ya está en `.gitignore`). "
           "El detalle de cada variable está en el **Manual de configuración**.")

    m.h2("Levantar el sistema")
    m.paso("Desde la carpeta del proyecto ejecuta:")
    m.codigo("docker compose up -d --build")
    m.p("La primera vez tarda entre 10 y 20 minutos, porque Docker descarga las imágenes y compila los 9 proyectos Java y el "
        "frontend. Las siguientes veces arranca en uno o dos minutos.")
    m.terminal("compose_up", "Contenedores creados con docker compose up")
    m.paso("Comprueba que los 14 contenedores están en marcha (estado **Up**):")
    m.terminal("compose_ps", "Estado de los 14 contenedores con docker compose ps", recorte=118)

    m.h2("Verificar que funciona")
    m.paso("Abre `https://localhost` en el navegador. Como el certificado es de prueba, el navegador mostrará un aviso: elige "
           "**Avanzado → Continuar a localhost**. Debe aparecer la página de inicio (capítulo 3).")
    m.paso("Abre **Eureka** en `http://localhost:8761`. En «Instances currently registered with Eureka» deben aparecer los 6 "
           "microservicios y el Gateway, con el catálogo en **2 instancias**.")
    m.figura("tec_eureka.png", "Servicios registrados en Eureka", [
        ("Instancias registradas", "Cada microservicio aparece con estado UP. MS-ANALISIS-SERVICE tiene 2 instancias (balanceo de carga)."),
    ], alto_max=15)
    m.paso("Comprueba que el **Config Server** entrega la configuración desde GitHub (usuario `root`, clave `123456`):")
    m.terminal("config_server", "Configuración entregada por el Config Server desde GitHub")
    m.paso("Abre la documentación **Swagger** de cualquier microservicio, por ejemplo `http://localhost:8084/doc/swagger-ui.html`.")
    m.figura("tec_swagger.png", "Documentación Swagger del microservicio de citas")
    m.paso("Abre **Mailpit** en `http://localhost:8025`: ahí llegan los correos del sistema (confirmación de cuenta, pagos, resultados) "
           "cuando se usa la instalación local.")
    m.figura("tec_mailpit.png", "Bandeja de correos de prueba (Mailpit)")

    m.h2("Primer ingreso como administrador")
    m.paso("Entra a `https://localhost/ingresar` con el correo y la contraseña que pusiste en `ADMIN_EMAIL` y `ADMIN_PASSWORD`.")
    m.paso("Si dejaste `ADMIN_PASSWORD` vacío, revisa Mailpit: llega un correo para crear la contraseña.")
    m.paso("Desde el panel de administración registra a los médicos y al personal, y configura los medios de pago (ver Manual de configuración).")

    m.h2("Detener y volver a iniciar")
    m.tabla("Comandos de uso diario", ["Acción", "Comando", "¿Se pierden datos?"], [
        ("Detener todo", "`docker compose down`", "No. Los datos quedan en los volúmenes."),
        ("Volver a iniciar", "`docker compose up -d`", "No."),
        ("Ver registros de un servicio", "`docker compose logs -f ms-cita-service`", "No."),
        ("Reiniciar un servicio", "`docker compose restart ms-pago-service`", "No."),
        ("Borrar todo, incluidos los datos", "`docker compose down -v`", "**Sí.** Úsalo solo para empezar de cero."),
    ], [4.5, 7.5, 5])

    # ------------------------------------------------------------ Forma C
    m.h1("Forma C: publicación en la nube (Microsoft Azure)")
    m.p("Así se publicó el aplicativo en internet. Se usó una **máquina virtual Linux en Microsoft Azure** (cuenta *Azure for "
        "Students*), con un nombre DNS gratuito de Azure y certificado HTTPS gratuito de Let's Encrypt. Todos los pasos se hicieron "
        "con la **CLI de Azure** (`az`) desde la computadora del desarrollador.")
    m.tabla("Recursos creados en Azure", ["Recurso", "Valor"], [
        ("Suscripción", "Azure for Students"),
        ("Grupo de recursos", "`clinica_grupo` (región North Central US)"),
        ("Máquina virtual", "`labvirgen-vm` — Standard_B2as_v2 (2 vCPU, 8 GB RAM), Ubuntu 24.04 LTS"),
        ("IP pública", "Estática, con etiqueta DNS `labvirgen`"),
        ("Dirección del sitio", "`labvirgen.northcentralus.cloudapp.azure.com`"),
        ("Firewall (NSG)", "`labvirgen-vmNSG`: solo puertos 22 (SSH), 80 y 443"),
        ("Acceso de administración", "SSH únicamente con llave (`~/.ssh/labvirgen_deploy`), sin contraseñas"),
    ], [5, 12])

    m.h2("Instalar la CLI de Azure e iniciar sesión")
    m.paso("Instala la CLI de Azure (en Linux, dentro de un entorno de Python):")
    m.codigo("python3 -m venv ~/.local/azure-cli\n~/.local/azure-cli/bin/pip install azure-cli\nalias az=~/.local/azure-cli/bin/az")
    m.p("En Windows se instala con el instalador MSI de Microsoft («Azure CLI»).")
    m.paso("Inicia sesión. El comando muestra un código; ábrelo en `https://login.microsoft.com/device` y entra con tu cuenta:")
    m.codigo("az login --use-device-code")
    m.paso("Comprueba la suscripción activa:")
    m.terminal("az_cuenta", "Suscripción de Azure activa")

    m.h2("Crear la llave SSH")
    m.p("El servidor no usa contraseñas: se entra con una **llave SSH**. Créala una sola vez en tu computadora:")
    m.codigo('ssh-keygen -t ed25519 -f ~/.ssh/labvirgen_deploy -C "labvirgen"')
    m.p("Se crean dos archivos: `labvirgen_deploy` (llave **privada**, no se comparte nunca) y `labvirgen_deploy.pub` (llave pública, "
        "que se instala en el servidor).")

    m.h2("Crear el grupo de recursos y la máquina virtual")
    m.paso("Crea el grupo de recursos:")
    m.codigo("az group create --name clinica_grupo --location northcentralus")
    m.paso("Crea la máquina virtual con IP pública estática y el nombre DNS `labvirgen`:")
    m.codigo("az vm create \\\n  --resource-group clinica_grupo --name labvirgen-vm \\\n  --image Canonical:ubuntu-24_04-lts:server:latest \\\n"
             "  --size Standard_B2as_v2 --os-disk-size-gb 64 \\\n  --admin-username julio \\\n  --ssh-key-values ~/.ssh/labvirgen_deploy.pub \\\n"
             "  --public-ip-sku Standard --public-ip-address-allocation static \\\n  --public-ip-address-dns-name labvirgen")
    m.p("La opción `--public-ip-address-dns-name labvirgen` hace que Azure le asigne el nombre gratuito "
        "`labvirgen.northcentralus.cloudapp.azure.com`. Se eligió 8 GB de RAM porque el sistema tiene 14 contenedores.")
    m.paso("Comprueba que la máquina está encendida:")
    m.terminal("az_vm", "Máquina virtual creada en Azure", ventana="julio@pc: ~", recorte=118)

    m.h2("Abrir los puertos en el firewall de Azure")
    m.p("Por defecto Azure solo deja pasar SSH. Se abre el puerto **80** (HTTP, necesario para obtener el certificado) y el **443** (HTTPS):")
    m.codigo("az network nsg rule create -g clinica_grupo --nsg-name labvirgen-vmNSG \\\n  -n Web --priority 110 --destination-port-ranges 80 443 \\\n  --access Allow --protocol '*'")
    m.terminal("az_nsg", "Reglas del firewall de Azure", ventana="julio@pc: ~", recorte=118)
    m.nota("Seguridad", "Los puertos internos (7070, 8761, 8080 a 8087, bases de datos y Mailpit) **no** están abiertos en Azure: "
           "desde internet solo se llega a la página web. El puerto 22 acepta conexiones de cualquier red, pero el servidor solo "
           "permite entrar con la llave SSH (las contraseñas están desactivadas).")

    m.h2("Conectarse al servidor por SSH")
    m.paso("Agrega un atajo en el archivo `~/.ssh/config` de tu computadora:")
    m.codigo("Host labvirgen\n    HostName labvirgen.northcentralus.cloudapp.azure.com\n    User julio\n    IdentityFile ~/.ssh/labvirgen_deploy\n    IdentitiesOnly yes")
    m.paso("Conéctate con `ssh labvirgen`:")
    m.terminal("ssh_entrar", "Conexión al servidor con la llave SSH", ventana="julio@labvirgen-vm: ~", recorte=118)

    m.h2("Descargar el proyecto en el servidor con Git")
    m.p("Ubuntu 24.04 ya trae **Git** instalado. Dentro del servidor, el código se descarga directamente desde el repositorio "
        "público de GitHub, igual que en la instalación local:")
    m.paso("Comprueba la versión de Git con `git --version` (debe ser 2.x).")
    m.paso("Clona la rama `microservicios` en la carpeta `clinica`:")
    m.codigo(f"cd ~\ngit clone --branch {RAMA} {GIT}.git clinica\ncd clinica")
    m.terminal("servidor_git_clone", "Descarga del proyecto en el servidor de Azure con git clone", ventana="julio@labvirgen-vm: ~", recorte=118)
    m.nota("El .env no viene en Git", "El repositorio no contiene contraseñas: el archivo `.env` está en `.gitignore`. "
           "Por eso, después de clonar, se crea a mano en el servidor (sección siguiente).")

    m.h2("Preparar el servidor")
    m.paso("Ejecuta el script que instala Docker, crea memoria swap y activa las actualizaciones de seguridad:")
    m.codigo("bash scripts/instalar-vm.sh")
    m.paso("Sal y vuelve a entrar por SSH para que el usuario pueda usar Docker.")

    m.h2("Configurar el .env del servidor")
    m.paso("Crea el archivo de configuración y edítalo con `nano .env`:")
    m.codigo("cp .env.example .env\nnano .env")
    m.paso("Pon el nombre DNS del servidor, claves nuevas y el correo real de Gmail:")
    m.codigo("SITE_ADDRESS=labvirgen.northcentralus.cloudapp.azure.com\nAPP_URL=https://labvirgen.northcentralus.cloudapp.azure.com\n"
             "DB_PASSWORD=<openssl rand -base64 24>\nJWT_SECRET=<openssl rand -base64 48>\nCLAVE_INTERNA=<openssl rand -hex 24>\n"
             "MAIL_HOST=smtp.gmail.com\nMAIL_PORT=587\nMAIL_AUTH=true\nMAIL_STARTTLS=true\nMAIL_USERNAME=<cuenta de Gmail>\n"
             "MAIL_PASSWORD=<contraseña de aplicación de 16 letras>")
    m.p("Las variables que tiene el `.env` del servidor (sin mostrar sus valores, que son secretos):")
    m.terminal("env_servidor", "Variables configuradas en el servidor", ventana="julio@labvirgen-vm: ~/clinica")

    m.h2("Levantar el sistema en el servidor")
    m.paso("Ejecuta `sudo docker compose up -d --build`. Con 2 CPU tarda de 10 a 20 minutos la primera vez.")
    m.paso("Comprueba que los 14 contenedores están en marcha:")
    m.terminal("servidor_ps", "Contenedores en marcha en el servidor de Azure", ventana="julio@labvirgen-vm: ~/clinica", recorte=118)

    m.h2("HTTPS automático")
    m.p("El contenedor **web** usa **Caddy**. Al ver en `SITE_ADDRESS` un nombre de dominio real, Caddy pide solo un certificado "
        "gratuito a **Let's Encrypt** (unos 30 segundos), lo renueva antes de que venza y redirige todo el tráfico HTTP a HTTPS.")
    m.terminal("https", "Comprobación de HTTPS y del certificado de Let's Encrypt", ventana="julio@pc: ~", recorte=118)
    m.p("Con esto el aplicativo queda publicado en internet, como se muestra en el capítulo 3.")

    m.h2("Actualizar el servidor con una nueva versión")
    m.p("Las nuevas versiones también llegan al servidor con Git. El flujo es: se guarda el cambio en la computadora, se sube "
        "a GitHub y el servidor lo descarga con `git pull`.")
    m.paso("En tu computadora, guarda y sube el cambio:")
    m.codigo(f"git add .\ngit commit -m \"Descripción del cambio\"\ngit push origin {RAMA}")
    m.paso("En el servidor, descarga la nueva versión y reconstruye los contenedores que cambiaron:")
    m.codigo(f"ssh labvirgen\ncd ~/clinica\nbash scripts/respaldo.sh\ngit pull origin {RAMA}\nsudo docker compose up -d --build")
    m.terminal("servidor_git_pull", "El servidor actualizado con git pull desde GitHub", ventana="julio@labvirgen-vm: ~/clinica")
    m.p("Los mismos pasos se pueden hacer desde la computadora con un solo comando, `bash scripts/actualizar.sh`: comprueba que "
        "el cambio ya está en GitHub, saca un respaldo de las 6 bases de datos, hace `git pull` en el servidor y reconstruye. "
        "Los datos de los pacientes no se pierden porque viven en volúmenes de Docker, no en la carpeta del código.")

    m.h2("Respaldos de las bases de datos")
    m.paso("En el servidor, ejecuta el respaldo. Guarda las 6 bases (4 de PostgreSQL y 2 de MySQL) en un solo archivo comprimido:")
    m.terminal("respaldo", "Respaldo de las 6 bases de datos en el servidor", ventana="julio@labvirgen-vm: ~/clinica")
    m.paso("Copia el respaldo a tu computadora: `scp labvirgen:clinica/respaldos/<archivo>.tar.gz .`")
    m.nota("Programar respaldos diarios", "Con `crontab -e` en el servidor se puede agregar la línea\n"
           "`0 3 * * * cd ~/clinica && bash scripts/respaldo.sh`\npara sacar un respaldo todos los días a las 3:00 a. m.")

    m.h2("Apagar o eliminar el servidor")
    m.tabla("Opciones para dejar de pagar", ["Acción", "Comando", "Efecto"], [
        ("Apagar (desasignar)", "`az vm deallocate -g clinica_grupo -n labvirgen-vm`", "Deja de cobrar la CPU; el disco y la IP siguen. Se vuelve a encender con `az vm start`."),
        ("Encender", "`az vm start -g clinica_grupo -n labvirgen-vm`", "El sitio vuelve a funcionar con los mismos datos."),
        ("Eliminar todo", "`az group delete -n clinica_grupo`", "**Irreversible.** Borra VM, disco, IP y red. Saca antes un respaldo."),
    ], [3.6, 7.4, 6])

    m.h1("Problemas frecuentes")
    m.tabla("Problemas frecuentes y su solución", ["Problema", "Causa probable", "Solución"], [
        ("La página no carga en `https://localhost`", "Los contenedores aún están arrancando", "Espera 1–2 minutos y revisa `docker compose ps`."),
        ("Error 502 o «Servicio no disponible»", "Un microservicio todavía no se registró en Eureka", "Espera 30 segundos o reinicia el servicio con `docker compose restart <servicio>`."),
        ("El navegador dice «La conexión no es privada» en local", "El certificado local es de prueba", "Es normal en localhost: elige Avanzado → Continuar."),
        ("No llegan los correos", "`.env` apunta a Mailpit o la contraseña de aplicación es incorrecta", "Revisa las variables MAIL_* (Manual de configuración, capítulo de correo)."),
        ("`permission denied` al usar docker", "El usuario no está en el grupo docker", "`sudo usermod -aG docker $USER` y vuelve a iniciar sesión."),
        ("`Permission denied (publickey)` al entrar por SSH", "No se está usando la llave correcta", "Usa `ssh -i ~/.ssh/labvirgen_deploy julio@<servidor>`."),
        ("No aparece «Instalar app» en el celular", "Ya está instalada o el navegador no lo admite", "Usa el menú del navegador → «Agregar a la pantalla principal»."),
        ("La computadora se pone lenta", "Poca memoria RAM", "Cierra otros programas; el sistema necesita unos 4 GB libres."),
    ], [5, 5, 7])


# ================================================================ MANUAL DE CONFIGURACIÓN
def manual_configuracion(m):
    m.portada(); m.indice_lugar()

    m.h1("Introducción", salto=False)
    m.p("Este manual explica **qué se puede configurar** en LabVirgen y **dónde** se hace. La configuración está en tres lugares:")
    m.tabla("Dónde se configura cada cosa", ["Lugar", "Qué se configura", "Quién lo hace"], [
        ("Archivo `.env`", "Claves, dominio, administrador inicial y correo", "Administrador del servidor"),
        ("Repositorio de configuración (Config Server)", "Ajustes de cada microservicio (puertos, Eureka, Feign, Circuit Breaker)", "Desarrollador"),
        ("Panel de administración (web)", "Medios de pago, catálogo de análisis, usuarios y auditoría", "Administrador del laboratorio"),
    ], [5, 7.5, 4.5])
    m.nota("Sobre las capturas", "Las pantallas del panel son capturas reales tomadas en una copia del sistema con datos de ejemplo. "
           "Los números de Yape y Plin y la cuenta bancaria que se ven son **valores de ejemplo**, no datos reales.")

    m.h1("Archivo de configuración .env")
    m.p("El archivo `.env` está en la carpeta principal del proyecto y lo leen todos los contenedores al arrancar. Se crea a partir "
        "de la plantilla `.env.example`. **Nunca** se sube a GitHub porque contiene contraseñas.")
    m.tabla("Variables del archivo .env", ["Variable", "Para qué sirve", "Ejemplo o cómo se obtiene"], [
        ("DB_PASSWORD", "Contraseña de PostgreSQL y MySQL", "`openssl rand -base64 24`"),
        ("JWT_SECRET", "Firma las sesiones de los usuarios (mínimo 32 caracteres)", "`openssl rand -base64 48`"),
        ("CLAVE_INTERNA", "Clave que usan los microservicios para hablar entre sí (OpenFeign)", "`openssl rand -hex 24`"),
        ("SITE_ADDRESS", "Dominio del sitio; Caddy pide el certificado HTTPS para él", "`localhost` o `labvirgen.northcentralus.cloudapp.azure.com`"),
        ("APP_URL", "Dirección que va en los enlaces de los correos", "`https://labvirgen.northcentralus.cloudapp.azure.com`"),
        ("HTTP_PORT", "Puerto HTTP del contenedor web", "`80`"),
        ("ADMIN_EMAIL", "Correo del administrador que se crea la primera vez", "Correo institucional"),
        ("ADMIN_PASSWORD", "Contraseña inicial del administrador (si está vacío, llega un correo para crearla)", "Vacío o una clave segura"),
        ("ADMIN_NOMBRES / ADMIN_APELLIDOS", "Nombre del administrador inicial", "—"),
        ("YAPE_NUMERO / YAPE_TITULAR", "Datos iniciales de Yape (después se cambian desde Ajustes)", "Opcional"),
        ("MAIL_HOST / MAIL_PORT", "Servidor de correo saliente", "`smtp.gmail.com` / `587` (o `mailpit` / `1025` en pruebas)"),
        ("MAIL_AUTH / MAIL_STARTTLS", "Si el servidor pide usuario y cifrado", "`true` / `true` con Gmail"),
        ("MAIL_USERNAME / MAIL_PASSWORD", "Cuenta y contraseña de aplicación del correo", "Ver capítulo 3"),
        ("MAIL_FROM / MAIL_FROM_NAME", "Remitente que ven los pacientes", "`Laboratorio Virgen de las Nieves`"),
    ], [4.3, 6.6, 6.1], tam=10)
    m.paso("Después de cambiar el `.env`, vuelve a crear los contenedores para que lean los valores nuevos:")
    m.codigo("docker compose up -d")
    m.nota("Atención", "`docker compose restart` **no** vuelve a leer el `.env`. Usa `docker compose up -d`, que recrea solo los "
           "contenedores cuya configuración cambió.")
    m.p("El administrador inicial solo se crea **la primera vez** que arranca el sistema. Si después cambias `ADMIN_EMAIL`, el "
        "administrador existente no se modifica: el correo se cambia desde **Mi cuenta** o desde la base de datos.")

    m.h1("Correo electrónico")
    m.p("El sistema envía correos para confirmar la cuenta, restablecer la contraseña, avisar pagos confirmados, resultados listos e "
        "invitaciones al personal. Hay dos modos:")
    m.tabla("Modos de correo", ["Modo", "Uso", "Configuración"], [
        ("Mailpit (pruebas)", "Instalación local: los correos no salen a internet, se ven en `http://localhost:8025`", "`MAIL_HOST=mailpit`, `MAIL_PORT=1025`, `MAIL_AUTH=false`"),
        ("Gmail (real)", "Servidor en la nube: los correos llegan al buzón de cada paciente", "`smtp.gmail.com`, puerto 587, usuario y contraseña de aplicación"),
    ], [3.5, 7, 6.5])
    m.h2("Crear la contraseña de aplicación de Gmail")
    m.paso("Entra a tu cuenta de Google y activa la **verificación en 2 pasos** (Seguridad → Verificación en 2 pasos).")
    m.paso("Abre `https://myaccount.google.com/apppasswords`, escribe el nombre «Laboratorio» y pulsa **Crear**.")
    m.paso("Copia la clave de **16 letras** que aparece (Google la muestra una sola vez).")
    m.paso("En el `.env` del servidor completa:")
    m.codigo("MAIL_HOST=smtp.gmail.com\nMAIL_PORT=587\nMAIL_AUTH=true\nMAIL_STARTTLS=true\nMAIL_USERNAME=tu-cuenta@gmail.com\n"
             "MAIL_PASSWORD=<clave de 16 letras sin espacios>\nMAIL_FROM=tu-cuenta@gmail.com")
    m.paso("Aplica el cambio. En el servidor también puedes usar el script, que prueba la clave antes de guardarla:")
    m.codigo("bash scripts/configurar-correo.sh tu-cuenta@gmail.com")
    m.nota("Remitente", "Con Gmail, `MAIL_FROM` debe ser la misma cuenta de `MAIL_USERNAME`: Gmail no permite enviar a nombre de otra dirección.")
    m.h2("Comprobar el envío")
    m.p("Registra una cuenta de prueba: debe llegar el correo «Confirma tu correo». En la instalación local se ve en Mailpit:")
    m.figura("correo_confirmar.png", "Correo de confirmación de cuenta")

    m.h1("Configuración de los microservicios")
    m.h2("Config Server y repositorio de configuración")
    m.p("La configuración de cada microservicio no está dentro del código: la entrega el **Config Server** (puerto 7070), que la lee del "
        "repositorio de GitHub `julioticacala53-web/ProyectoMS`, carpeta `clinica-config`. Así se cambia un ajuste sin recompilar.")
    m.tabla("Archivos del repositorio de configuración", ["Archivo", "Contenido"], [
        ("application-development.yml", "Ajustes comunes: Eureka, Circuit Breaker, Feign, formato de fechas y números."),
        ("ms-usuario-service-development.yml", "Puerto 8081, base ms_usuario, correo y sesiones."),
        ("ms-analisis-service-development.yml", "Puerto 8082/8083, base ms_analisis (MySQL)."),
        ("ms-cita-service-development.yml", "Puerto 8084, base ms_cita, horarios de atención."),
        ("ms-pago-service-development.yml", "Puerto 8085, base ms_pago (MySQL), tamaño de comprobantes."),
        ("ms-resultado-service-development.yml", "Puerto 8086, base ms_resultado, informe PDF."),
        ("ms-auditoria-service-development.yml", "Puerto 8087, base ms_auditoria."),
        ("ms-gateway-server-development.yml", "Rutas del Gateway (/api/... → microservicio) y CORS."),
    ], [6.5, 10.5])
    m.p("Las contraseñas **no** están en ese repositorio: los archivos usan variables como `${DB_PASSWORD}` que se toman del `.env`.")
    m.terminal("config_server", "El Config Server entrega la configuración leída de GitHub")
    m.p("Para aplicar un cambio en el repositorio de configuración: haz *commit* y *push* en GitHub y reinicia el microservicio "
        "(`docker compose restart ms-cita-service`).")

    m.h2("Puertos y Gateway")
    m.tabla("Puertos de los servicios", ["Servicio", "Puerto", "Abierto a internet"], [
        (a, b, "Sí (página web)" if a.startswith("web") else "No") for a, b, _ in ARQ_FILAS
    ], [6, 4, 7])
    m.p("El navegador nunca habla directo con un microservicio: todas las llamadas van a `/api/...`, Caddy las pasa al **Gateway** (8080) "
        "y el Gateway las reparte según la ruta (por ejemplo `/api/citas/**` → ms-cita-service).")

    m.h2("Eureka, Swagger y la comunicación entre servicios")
    m.vinetas([
        "**Eureka** (`http://localhost:8761`): muestra los servicios registrados (figura siguiente).",
        "**Swagger**: cada microservicio publica su documentación en `http://localhost:<puerto>/doc/swagger-ui.html`.",
        "**OpenFeign**: los servicios se llaman entre sí por su nombre en Eureka (por ejemplo, citas pide el catálogo a `ms-analisis-service`).",
        "**Circuit Breaker**: si un servicio no responde, se devuelve una respuesta de respaldo (*fallback*) en lugar de un error.",
        "**LoadBalancer**: las llamadas al catálogo se reparten entre sus 2 instancias (8082 y 8083).",
    ])
    m.figura("tec_eureka.png", "Panel de Eureka con los servicios registrados", alto_max=14)
    m.figura(FIG / "fig05-feign-cb-lb.png", "OpenFeign, Circuit Breaker y LoadBalancer")
    m.p("En el servidor estos puertos están cerrados a internet. Para verlos desde tu computadora se usa un **túnel SSH**:")
    m.codigo("ssh -L 8761:localhost:8761 -L 8084:localhost:8084 labvirgen\n# luego abre http://localhost:8761 y http://localhost:8084/doc/swagger-ui.html")

    m.h1("Dominio, HTTPS y seguridad del servidor")
    m.h2("Dominio y certificado")
    m.p("El nombre `labvirgen.northcentralus.cloudapp.azure.com` es gratuito y lo da Azure a la IP pública de la máquina virtual. "
        "Se puede ver o cambiar con:")
    m.codigo("az network public-ip update -g clinica_grupo -n labvirgen-vmPublicIP --dns-name labvirgen")
    m.p("Para usar un dominio propio (por ejemplo `labvirgen.pe`): se crea en el proveedor del dominio un registro **A** que apunte a la "
        "IP del servidor y se cambian `SITE_ADDRESS` y `APP_URL` en el `.env`. Caddy obtiene el nuevo certificado solo.")
    m.h2("Seguridad")
    m.tabla("Medidas de seguridad configuradas", ["Medida", "Dónde", "Detalle"], [
        ("Firewall de Azure", "NSG labvirgen-vmNSG", "Solo entran los puertos 22, 80 y 443."),
        ("SSH solo con llave", "`/etc/ssh/sshd_config.d/10-solo-llave.conf`", "Contraseñas y acceso como root desactivados."),
        ("HTTPS obligatorio", "Caddy", "El puerto 80 redirige a 443; certificado de Let's Encrypt."),
        ("Cabeceras de seguridad", "`frontend/Caddyfile`", "CSP estricta, HSTS, X-Frame-Options, sin scripts externos."),
        ("Sesiones", "Cookie JWT HttpOnly + protección CSRF", "Cerrar sesión o desactivar la cuenta corta el acceso en todos los servicios."),
        ("Contraseñas", "ms-usuario-service", "Guardadas cifradas con BCrypt; límite de intentos de ingreso."),
        ("Auditoría", "ms-auditoria-service", "Cada acción queda registrada en una cadena SHA-256 que no se puede alterar."),
        ("Resultados", "Base ms_resultado", "Un resultado validado no se puede modificar (regla en la base de datos)."),
    ], [4, 5.5, 7.5], tam=10)

    m.h1("Configuración desde el panel de administración")
    m.p("El administrador entra con su cuenta en **Ingresar**. En el menú de la izquierda tiene, además de las opciones del personal, "
        "**Usuarios**, **Catálogo**, **Auditoría** y **Ajustes**.")

    m.h2("Medios de pago (Ajustes)")
    m.p("En **Ajustes** se activan y configuran los medios de pago que verán los pacientes al pagar en línea: **Yape**, **Plin** y "
        "**Transferencia bancaria**. El pago en la sede siempre está disponible.")
    m.figura("adm_ajustes.png", "Ajustes de pago", [
        ("Número de celular (Yape)", "Número al que los pacientes envían el pago."),
        ("Titular", "Nombre que aparece en Yape; el paciente lo compara antes de pagar."),
        ("Guardar", "Guarda los cambios de ese medio de pago."),
        ("Cambiar QR", "Sube la imagen del código QR de Yape (JPG o PNG)."),
        ("Desactivar", "Oculta ese medio de pago a los pacientes sin borrar sus datos."),
        ("Plin", "Mismos campos que Yape: número, titular y QR."),
        ("Transferencia bancaria", "Banco, titular, número de cuenta y CCI para transferencias."),
    ], alto_max=20)
    m.paso("Entra a **Ajustes**.")
    m.paso("En **Yape**, escribe el número y el titular y pulsa **Guardar**. Luego pulsa **Cambiar QR** y elige la imagen del QR.")
    m.paso("Repite con **Plin** si el laboratorio lo usa.")
    m.paso("En **Transferencia bancaria**, elige el banco, escribe titular, número de cuenta y CCI, y pulsa **Guardar**.")
    m.paso("Comprueba el resultado entrando como paciente: al pagar aparecen solo los medios activos.")

    m.h2("Catálogo de análisis")
    m.figura("adm_catalogo.png", "Catálogo de análisis", [
        ("Nuevo análisis", "Agrega un análisis al catálogo."),
        ("Fila del análisis", "Muestra área, preparación, parámetros y precio."),
        ("Editar", "Cambia los datos o desactiva el análisis."),
    ])
    m.figura("adm_catalogo_editar.png", "Edición de un análisis", [
        ("Código y nombre", "Identifican el análisis en el catálogo y en el informe."),
        ("Precio y entrega", "Lo que paga el paciente y en cuánto tiempo recibe el resultado."),
        ("Parámetros", "Cada valor que se mide, con su unidad y rango de referencia (sirven para marcar valores fuera de rango)."),
        ("Guardar", "Aplica los cambios; se ven al instante en la página pública."),
    ])

    m.h2("Usuarios: médicos y personal")
    m.figura("adm_usuarios.png", "Administración de usuarios", [
        ("Usuarios", "Médicos, personal, administradores y pacientes."),
        ("Catálogo", "Análisis y precios."),
        ("Auditoría", "Registro de todas las acciones."),
        ("Ajustes", "Medios de pago."),
        ("Registrar médico", "Crea la cuenta de un médico y le envía una invitación por correo."),
        ("Registrar personal", "Crea la cuenta de un tecnólogo o técnico de laboratorio."),
        ("Filtros", "Muestra solo médicos, personal, administradores o pacientes."),
        ("Buscador", "Busca por nombre, DNI, CMP o correo."),
        ("Desactivar", "Quita el acceso a la cuenta en todo el sistema (en menos de 15 segundos)."),
    ])
    m.paso("Pulsa **Registrar médico** y completa sus datos:")
    m.figura("adm_medico.png", "Registro de un médico", [
        ("Nombres y apellidos", "Como aparecerán en los informes."),
        ("DNI y sexo", "Identificación del profesional."),
        ("Correo", "Será su usuario; ahí le llega la invitación."),
        ("N.° de colegiatura CMP", "Obligatorio y único; se muestra en el informe."),
        ("N.° RNE", "Registro de especialista, si tiene."),
        ("Especialidad", "Se elige de la lista; si no está, «Otra especialidad…»."),
        ("Registrar y enviar invitación", "Crea la cuenta y envía el correo para que el médico cree su contraseña (válido 72 horas)."),
    ])
    m.paso("El médico recibe el correo, crea su contraseña y ya puede ingresar. Para el personal el proceso es el mismo con **Registrar personal**.")
    m.h3("Pacientes que no confirmaron su correo")
    m.figura("adm_pacientes.png", "Acciones sobre pacientes sin verificar", [
        ("Pestaña Pacientes", "Lista todas las cuentas de pacientes."),
        ("Paciente sin verificar", "No abrió el enlace del correo de confirmación."),
        ("Reenviar", "Le envía de nuevo el correo de confirmación."),
        ("Corregir correo", "Si escribió mal su correo, se corrige y la confirmación llega a la dirección correcta."),
        ("Confirmar", "Confirma la cuenta a mano (por ejemplo, si el paciente vino a la sede con su DNI)."),
    ])

    m.h2("Auditoría")
    m.figura("adm_auditoria.png", "Registro de auditoría", [
        ("Filtro de acciones", "Muestra solo un tipo de acción (ingresos, pagos, resultados…)."),
        ("Buscador", "Busca por correo o detalle."),
        ("Verificar integridad", "Recalcula la cadena SHA-256 y confirma que nadie modificó ni borró registros."),
        ("Registro", "Fecha, usuario, acción, detalle e IP de cada evento."),
    ])
    m.figura("adm_integridad.png", "Resultado de la verificación de integridad")

    m.h1("Aplicación móvil (PWA)")
    m.p("La instalación en el celular se configura con estos archivos de `frontend/public/`:")
    m.tabla("Archivos de la aplicación instalable", ["Archivo", "Qué configura"], [
        ("manifest.webmanifest", "Nombre, colores (#2B3035), íconos, pantalla completa y accesos directos «Reservar cita» y «Mis resultados»."),
        ("icon-192.png / icon-512.png", "Íconos de la app (el de 512 sirve también como ícono adaptable de Android)."),
        ("apple-touch-icon.png", "Ícono para iPhone."),
        ("sw.js", "Service worker: guarda la página «Sin conexión» para mostrarla si no hay internet. Nunca guarda datos de pacientes."),
        ("offline.html / offline.css", "Página que se muestra cuando el celular no tiene conexión."),
    ], [5, 12])
    m.p("Si se cambia el ícono o el nombre, hay que publicar de nuevo (`bash scripts/actualizar.sh`). En los celulares que ya tienen la app "
        "el cambio aparece al abrirla con internet.")

    m.h1("Respaldos y mantenimiento")
    m.tabla("Tareas de mantenimiento", ["Tarea", "Comando (en el servidor)", "Frecuencia sugerida"], [
        ("Respaldo de las bases", "`bash scripts/respaldo.sh`", "Diaria (con cron)"),
        ("Actualizar a una nueva versión", "`bash scripts/actualizar.sh` (desde la PC)", "Cada cambio"),
        ("Ver registros", "`sudo docker compose logs -f ms-cita-service`", "Cuando hay un problema"),
        ("Actualizaciones del sistema", "Automáticas (unattended-upgrades)", "—"),
        ("Liberar espacio", "`sudo docker image prune -f`", "Mensual"),
    ], [5, 7, 5])
    m.terminal("respaldo", "Respaldo de las bases en el servidor", ventana="julio@labvirgen-vm: ~/clinica")
    m.p("Para restaurar un respaldo se descomprime el archivo y se cargan los `.sql` de cada base con `psql` (PostgreSQL) o `mysql` (MySQL) "
        "dentro de su contenedor.")

    m.h1("Guía rápida: quiero cambiar…")
    m.tabla("Dónde se cambia cada cosa", ["Quiero cambiar…", "Dónde"], [
        ("El número de Yape o Plin, o el QR", "Panel → Ajustes"),
        ("La cuenta bancaria para transferencias", "Panel → Ajustes → Transferencia bancaria"),
        ("El precio o la preparación de un análisis", "Panel → Catálogo → Editar"),
        ("Agregar un médico o técnico", "Panel → Usuarios → Registrar médico / Registrar personal"),
        ("Quitar el acceso a alguien", "Panel → Usuarios → Desactivar"),
        ("La cuenta de correo que envía los mensajes", "`.env` (MAIL_*) y `docker compose up -d`"),
        ("La dirección del sitio", "`.env` (SITE_ADDRESS y APP_URL)"),
        ("Un puerto o una ruta del Gateway", "Repositorio ProyectoMS/clinica-config"),
        ("Quién puede entrar al servidor", "`~/.ssh/authorized_keys` del servidor y firewall de Azure"),
        ("El ícono o el nombre de la app del celular", "`frontend/public/manifest.webmanifest` y los íconos"),
    ], [8, 9])


# ================================================================ MANUAL DE USO
def manual_uso(m):
    m.portada(); m.indice_lugar()

    m.h1("Introducción", salto=False)
    m.p("Este manual explica cómo usar LabVirgen según el tipo de usuario. Cada pantalla se muestra con una captura real y recuadros "
        "rojos numerados; debajo de cada figura, una tabla explica para qué sirve cada elemento señalado.")
    m.tabla("Tipos de usuario", ["Usuario", "Qué hace en el sistema", "Capítulo"], [
        ("Visitante", "Ve el catálogo y precios, verifica informes y pregunta en el chat (sin cuenta).", "3"),
        ("Paciente", "Reserva citas, paga en línea, sigue su muestra y descarga sus resultados.", "4"),
        ("Personal del laboratorio", "Recibe muestras, confirma pagos, carga y valida resultados.", "5"),
        ("Médico", "Ve los casos de los pacientes que le asignaron.", "6"),
        ("Administrador", "Gestiona usuarios, catálogo, medios de pago y auditoría.", "7"),
    ], [4, 10.5, 2.5])
    m.nota("Sobre las capturas", "Las capturas son reales y se tomaron en una copia del sistema con **datos de ejemplo**: los "
           "pacientes, médicos, números de Yape y Plin y la cuenta bancaria que aparecen son ficticios.")

    m.h1("Conceptos básicos")
    m.h2("Estados de una cita")
    m.tabla("Estados por los que pasa una cita", ["Estado", "Significa", "Quién lo cambia"], [
        ("Reservada (pendiente)", "La cita está agendada; falta tomar la muestra.", "Paciente al reservar"),
        ("Muestra recibida", "El laboratorio tomó la muestra y le asignó un código único.", "Personal"),
        ("En análisis", "La muestra se está procesando.", "Personal"),
        ("En validación", "Los resultados están cargados y esperan la revisión de un segundo profesional.", "Personal"),
        ("Resultado listo (publicado)", "El informe fue validado; el paciente lo ve y lo descarga.", "Personal (validación)"),
        ("Cancelada", "La cita se anuló.", "Paciente o personal"),
    ], [4.5, 8.5, 4])
    m.h2("Estados de un pago")
    m.tabla("Estados de un pago", ["Estado", "Significa"], [
        ("Pendiente", "Aún no se pagó (o se pagará en la sede)."),
        ("Por confirmar", "El paciente registró su pago en línea; el personal lo está revisando."),
        ("Confirmado", "El personal verificó el pago. Llega un correo al paciente."),
        ("Observado", "Algo no coincide (monto u operación). El paciente debe corregirlo."),
    ], [4.5, 12.5])
    m.h2("Códigos que verás")
    m.vinetas([
        "**Código de orden** (por ejemplo `VN-2612-0006`): identifica la cita. Se usa como concepto al pagar.",
        "**Código de muestra** (por ejemplo `M-261210-PAUQ`): identifica el tubo desde la toma hasta el resultado.",
        "**Código de verificación** (por ejemplo `GUAKACY4PN`) y **QR**: van en el informe PDF y prueban que es auténtico.",
    ])
    m.h2("Doble validación")
    m.p("Ningún resultado se publica sin una **segunda mirada**: un profesional carga los valores y **otro distinto** los valida. Si "
        "algo no cuadra, el segundo lo devuelve para corregirlo.")

    m.h1("Páginas públicas (sin cuenta)")
    m.h2("Página de inicio")
    m.figura("pub_inicio.png", "Página de inicio", [
        ("Logo LabVirgen", "Vuelve al inicio."),
        ("Menú principal", "Análisis, Proceso, Compromiso y Verificar informe."),
        ("Instalar app", "Instala LabVirgen en la computadora o el celular."),
        ("Ingresar", "Inicio de sesión."),
        ("Reservar", "Empieza una reserva."),
        ("Reservar análisis", "Botón principal para reservar."),
        ("Ver el proceso", "Explica las etapas de la muestra."),
        ("¿Dudas?", "Abre el asistente de chat."),
    ])
    m.h2("Catálogo de análisis y precios")
    m.figura("pub_analisis.png", "Catálogo público de análisis", [
        ("Buscador", "Escribe el nombre del análisis (por ejemplo «glucosa»)."),
        ("Filtros por área", "Hematología, Bioquímica, Hormonas, etc."),
        ("Fila del análisis", "Nombre, preparación (ayuno), tiempo de entrega, precio y botón Reservar."),
    ])
    m.h2("Verificar un informe")
    m.p("Cualquier persona (por ejemplo, una empresa o un médico externo) puede comprobar que un informe es auténtico, sin cuenta.")
    m.paso("Entra a **Verificar informe** o escanea el **QR** del PDF con la cámara del celular.")
    m.paso("Escribe el código de verificación y pulsa **Verificar**.")
    m.figura("pub_verificar.png", "Verificación pública de un informe", [
        ("Código de verificación", "Está impreso en el PDF, junto al QR."),
        ("Verificar", "Consulta el informe en el sistema."),
        ("Resultado", "Muestra orden, paciente (con datos ocultos en parte), análisis, fecha y quién validó. Si no es auténtico, lo indica."),
    ])
    m.h2("Asistente de chat")
    m.figura("pub_chat.png", "Asistente de chat", [
        ("Pregunta", "Elige una pregunta sugerida o escribe la tuya."),
        ("Respuesta", "Responde sobre horarios, precios, preparación y formas de pago."),
        ("Caja de texto", "Escribe tu pregunta y pulsa enviar."),
    ])

    m.h1("Paciente")
    m.h2("Crear una cuenta")
    m.paso("Pulsa **Ingresar** y luego **Regístrate gratis** (o entra a la página de registro).")
    m.paso("Completa tus datos y pulsa **Crear mi cuenta**:")
    m.figura("pub_registro.png", "Formulario de registro", [
        ("Nombres y apellidos", "Como figuran en tu DNI; saldrán en el informe."),
        ("DNI", "8 dígitos. Solo puede haber una cuenta de paciente por DNI."),
        ("Fecha de nacimiento", "Sirve para los valores de referencia según la edad."),
        ("Sexo", "Algunos rangos de referencia dependen del sexo."),
        ("Celular", "9 dígitos; para avisos del laboratorio."),
        ("Correo electrónico", "Será tu usuario. Ahí llega la confirmación."),
        ("Contraseña", "Mínimo 8 caracteres con letras y números; la barra indica qué tan segura es."),
        ("Repetir contraseña", "Debe coincidir."),
        ("Autorización de datos", "Aceptación del tratamiento de datos de salud (Ley N.° 29733). Obligatoria."),
        ("Crear mi cuenta", "Registra la cuenta y envía el correo de confirmación."),
    ])
    m.paso("Abre tu correo y pulsa **Confirmar mi correo**. Si no lo ves, revisa **Spam** y **Promociones**.")
    m.figura("correo_confirmar.png", "Correo «Confirma tu correo»")
    m.nota("¿No llegó el correo?", "En la pantalla de ingreso puedes pedir que se reenvíe. Si escribiste mal tu correo, el laboratorio "
           "puede corregirlo o confirmar tu cuenta cuando vayas a la sede con tu DNI.")

    m.h2("Ingresar")
    m.figura("pub_ingresar.png", "Inicio de sesión", [
        ("Correo electrónico", "El que usaste al registrarte."),
        ("Contraseña", "Pulsa «Mostrar» para ver lo que escribiste."),
        ("¿Olvidaste tu contraseña?", "Envía un correo para crear una nueva."),
        ("Ingresar", "Entra a tu panel. El sistema te lleva directo a tu espacio según tu tipo de cuenta."),
        ("Regístrate gratis", "Crea una cuenta nueva."),
    ])

    m.h2("Panel del paciente")
    m.figura("pac_panel.png", "Panel del paciente", [
        ("Inicio", "Tu resumen: próxima cita y resultados."),
        ("Reservar", "Reserva una nueva cita."),
        ("Mi cuenta", "Tus datos, contraseña y sesiones."),
        ("Nueva cita", "Acceso rápido para reservar."),
        ("Próxima cita", "Fecha, hora, análisis, preparación y estado del pago."),
        ("Resultados listos", "Cuántos resultados nuevos tienes."),
        ("Mis citas y resultados", "Historial completo; pulsa una fila para ver el detalle."),
        ("Instalar app", "Instala LabVirgen en tu dispositivo."),
        ("Salir", "Cierra la sesión."),
    ])

    m.h2("Reservar una cita")
    m.figura("pac_reservar.png", "Reserva de una cita", [
        ("Análisis", "Elige uno o varios análisis de la lista. Se indica si requieren ayuno."),
        ("Médico que te indicó los análisis", "Opcional: para que el médico reciba tu resultado."),
        ("¿Dónde tomamos la muestra?", "En la sede (sin costo) o a domicilio (con costo adicional y dirección)."),
        ("Día", "Elige la fecha disponible."),
        ("Hora", "Las horas ocupadas no aparecen."),
        ("¿Cómo vas a pagar?", "Yape, Plin, transferencia bancaria o en la sede."),
        ("Resumen", "Análisis, lugar, fecha y total a pagar."),
        ("Confirmar reserva", "Registra la cita y te muestra el código de orden."),
    ])
    m.paso("Elige los análisis, el lugar, el día y la hora.")
    m.paso("Elige cómo vas a pagar y revisa el **Resumen**.")
    m.paso("Pulsa **Confirmar reserva**. La cita aparece en tu panel y te llega un correo.")

    m.h2("Ver el detalle y seguimiento de una cita")
    m.figura("pac_detalle.png", "Detalle y seguimiento de una cita", [
        ("Código de orden", "Identifica tu cita."),
        ("Seguimiento", "Muestra en qué etapa está tu muestra: reservada, recibida, en análisis, en validación, resultado listo."),
        ("Pagar en línea", "Abre el pago con Yape, Plin o transferencia."),
        ("Cancelar cita", "Anula la cita si aún no se tomó la muestra."),
    ])

    m.h2("Pagar en línea")
    m.p("Puedes pagar con **Yape**, **Plin** o **transferencia bancaria**. El pago lo verifica el personal del laboratorio y te llega un "
        "correo cuando se confirma.")
    m.figura("pac_pagar_yape.png", "Pago con Yape", [
        ("Medios de pago", "Pestañas Yape, Plin y Transferencia."),
        ("Monto exacto", "Paga exactamente este monto y pon el código de la cita como concepto."),
        ("QR y número", "Escanea el QR desde Yape o copia el número con el botón «Copiar»."),
        ("Número de operación", "Está en el comprobante de Yape."),
        ("Celular desde el que pagaste", "Ayuda al personal a ubicar tu pago."),
        ("Captura del comprobante", "Opcional: sube la imagen (JPG o PNG, máx. 2 MB)."),
        ("Registrar mi pago", "Envía los datos al laboratorio para su verificación."),
    ])
    m.figura("pac_pagar_plin.png", "Pago con Plin", [
        ("Medios de pago", "Pestaña Plin seleccionada."),
        ("Monto exacto", "Monto a pagar."),
        ("QR y número", "Escanea desde la app de tu banco o copia el número."),
        ("Número de operación", "Está en el comprobante de Plin."),
        ("Celular", "Desde el que pagaste."),
        ("Captura del comprobante", "Opcional."),
        ("Registrar mi pago", "Envía el pago para verificación."),
    ])
    m.figura("pac_pagar_transf.png", "Pago por transferencia bancaria", [
        ("Medios de pago", "Pestaña Transferencia seleccionada."),
        ("Monto exacto", "Monto a transferir."),
        ("Datos de la cuenta", "Banco, titular, número de cuenta y CCI, con botón Copiar."),
        ("Número de operación", "Está en la constancia de tu banco."),
        ("Banco de origen", "Desde qué banco transferiste."),
        ("Captura de la constancia", "Opcional."),
        ("Registrar mi pago", "Envía el pago para verificación."),
    ])
    m.nota("Seguridad", "El laboratorio **nunca** te pedirá claves, tokens ni códigos de tu banco o billetera. Solo el número de operación.")

    m.h2("Ver y descargar tus resultados")
    m.paso("En tu panel pulsa **Ver resultado** en la cita (o abre el correo «Tu resultado está listo»).")
    m.figura("pac_informe.png", "Informe de resultados", [
        ("Volver", "Regresa a tu panel."),
        ("Ver PDF", "Abre el informe oficial en una pestaña nueva."),
        ("Descargar PDF", "Guarda el informe en tu dispositivo."),
        ("Encabezado", "Orden, muestra, paciente, fecha de toma y médico."),
        ("Resultados", "Cada valor con su rango de referencia; los valores fuera de rango se marcan en rojo."),
    ])
    m.figura("pac_informe_fin.png", "Final del informe: validación y código de verificación")
    m.p("El **PDF** es el documento oficial. Lleva el **QR** y el código de verificación para que cualquiera compruebe que es auténtico:")
    m.figura("pdf_informe-1.png", "Informe PDF con código QR", alto_max=18)

    m.h2("Mi cuenta")
    m.figura("pac_cuenta.png", "Mi cuenta", [
        ("Mis datos", "Nombre, correo, DNI y fecha de nacimiento (los cambia el laboratorio presentando el DNI)."),
        ("Celular", "Puedes actualizarlo tú."),
        ("Cambiar contraseña", "Escribe la actual y la nueva dos veces."),
        ("Botón cambiar contraseña", "Guarda la nueva contraseña."),
        ("Cerrar otras sesiones", "Cierra tu cuenta en todos los demás dispositivos."),
        ("Descargar mis datos", "Descarga toda tu información personal (derecho de acceso, Ley N.° 29733)."),
    ])

    m.h2("Usarlo desde el celular")
    m.p("En el celular, el panel tiene una **barra inferior** con Inicio, Reservar y Mi cuenta. Todo lo anterior funciona igual. Para "
        "instalar la app, ver el capítulo 4 del Manual de instalación.")
    m.figura(["mov_panel.png", "mov_reservar.png", "mov_pagar.png"], "El paciente en el celular", alto_max=12)

    m.h1("Personal del laboratorio")
    m.h2("Agenda del día")
    m.figura("per_agenda.png", "Agenda del laboratorio", [
        ("Agenda", "Citas del día y acciones pendientes."),
        ("Laboratorio", "Carga y validación de resultados (el número rojo indica pendientes)."),
        ("Pagos", "Pagos en línea por confirmar."),
        ("Pacientes", "Buscar pacientes y ver su historial."),
        ("Fecha", "Cambia el día que se muestra."),
        ("Indicadores", "Citas del día, por recibir, en laboratorio, cobrado hoy y citas de la semana."),
        ("Filtros", "Todas, por recibir, en análisis, por validar, listas."),
        ("Validar", "Abre la validación de resultados de esa cita."),
        ("Cargar resultados", "Abre la carga de valores."),
        ("Iniciar análisis", "Marca que la muestra entró a proceso."),
        ("Recibir muestra", "Registra la toma de muestra."),
    ])
    m.h2("Recibir la muestra")
    m.paso("En la agenda, pulsa **Recibir muestra** en la cita del paciente que llegó.")
    m.figura("per_recibir.png", "Recepción de muestra con cobro en sede", [
        ("Recibir muestra", "Ventana de recepción."),
        ("Aviso de pago", "Si el pago no está confirmado, el sistema lo indica."),
        ("Cobré y recibo la muestra", "Registra el cobro en sede y la recepción en un solo paso; se genera el código de muestra."),
        ("Volver", "Cierra sin cambios."),
    ])
    m.paso("Cuando la muestra entra a proceso, pulsa **Iniciar análisis**.")

    m.h2("Confirmar pagos en línea")
    m.figura("per_pagos.png", "Pagos en línea por confirmar", [
        ("Tarjeta del pago", "Medio, monto, número de operación, celular o banco, paciente y comprobante."),
        ("Observar", "Si algo no coincide; el paciente recibe el motivo y puede corregirlo."),
        ("Confirmar", "Después de verificar en Yape, Plin o el banco que el dinero llegó."),
    ])
    m.paso("Revisa en la app del laboratorio (Yape, Plin o banco) que exista la operación con ese número y monto.")
    m.paso("Pulsa **Confirmar**. Si no coincide, pulsa **Observar** y escribe el motivo.")

    m.h2("Cargar resultados")
    m.figura("per_cargar.png", "Carga de resultados", [
        ("Lista de trabajo", "Pacientes por estado: por cargar, en validación, por devolver."),
        ("Paciente elegido", "Orden, análisis y código de muestra."),
        ("Valores", "Escribe cada resultado; se muestra la unidad y el rango de referencia."),
        ("Observación", "Comentario opcional que sale en el informe."),
        ("Guardar y enviar a validación", "Pasa el caso a otro profesional para su revisión."),
    ])
    m.h2("Validar o devolver resultados")
    m.p("La validación la hace **un profesional distinto** al que cargó los valores.")
    m.figura("per_validar.png", "Validación de resultados", [
        ("Caso por validar", "Lo cargó otro profesional."),
        ("Valores cargados", "Revisa cada resultado con su rango; los fuera de rango se resaltan."),
        ("Devolver", "Regresa el caso a carga con un comentario."),
        ("Validar", "Publica el resultado: se genera el PDF con QR y se avisa al paciente y al médico."),
    ])
    m.nota("Importante", "Un resultado validado **no se puede modificar**. Revisa con cuidado antes de pulsar Validar.")
    m.h2("Pacientes")
    m.figura("per_pacientes.png", "Ficha de un paciente", [
        ("Datos del paciente", "Nombre, DNI, edad, celular y correo."),
        ("Historial", "Todas sus citas con estado y acceso a los resultados."),
    ])

    m.h1("Médico")
    m.p("El médico recibe una **invitación por correo** del administrador, crea su contraseña y entra con **Ingresar**. Ve solo los "
        "casos de los pacientes que le asignaron (porque lo indicaron al reservar o porque el laboratorio lo asignó).")
    m.figura("med_panel.png", "Panel del médico", [
        ("Mis casos", "Lista de pacientes asignados."),
        ("Buscador", "Busca por DNI, nombre u orden."),
        ("Indicadores", "Casos asignados, resultados listos y con valores fuera de rango."),
        ("Filtros", "Todos, listos, en proceso, fuera de rango."),
        ("Abrir", "Muestra el informe del paciente y su PDF."),
    ])
    m.p("Cuando un resultado se publica, el médico recibe un correo «Resultado publicado».")

    m.h1("Administrador")
    m.p("El administrador tiene todo lo del personal, más estas opciones. El detalle de cada pantalla está en el **Manual de configuración**.")
    m.figura("adm_usuarios.png", "Panel del administrador", [
        ("Usuarios", "Médicos, personal, administradores y pacientes."),
        ("Catálogo", "Análisis y precios."),
        ("Auditoría", "Registro de acciones."),
        ("Ajustes", "Medios de pago."),
        ("Registrar médico", "Alta de un médico con invitación."),
        ("Registrar personal", "Alta de un tecnólogo o técnico."),
        ("Filtros", "Tipo de usuario."),
        ("Buscador", "Nombre, DNI, CMP o correo."),
        ("Desactivar", "Quita el acceso."),
    ])
    m.tabla("Tareas del administrador", ["Tarea", "Dónde"], [
        ("Registrar un médico o técnico", "Usuarios → Registrar médico / Registrar personal"),
        ("Ayudar a un paciente que no confirmó su correo", "Usuarios → Pacientes → Reenviar / Corregir correo / Confirmar"),
        ("Cambiar precios o agregar análisis", "Catálogo"),
        ("Activar Yape, Plin o transferencia", "Ajustes"),
        ("Revisar quién hizo qué", "Auditoría"),
    ], [8, 9])

    m.h1("Recorrido completo de una muestra")
    m.figura(FIG / "fig02-recorrido-get.png", "Recorrido de una solicitud por los microservicios")
    m.tabla("De la reserva al resultado", ["N.°", "Quién", "Qué hace", "Estado"], [
        ("1", "Paciente", "Se registra, confirma su correo y reserva la cita.", "Reservada"),
        ("2", "Paciente", "Paga con Yape, Plin o transferencia (o paga en la sede).", "Pago por confirmar"),
        ("3", "Personal", "Confirma el pago.", "Pago confirmado"),
        ("4", "Personal", "Recibe la muestra (código único) y asigna el médico si hace falta.", "Muestra recibida"),
        ("5", "Personal", "Inicia el análisis.", "En análisis"),
        ("6", "Profesional 1", "Carga los valores y los envía a validación.", "En validación"),
        ("7", "Profesional 2", "Valida (o devuelve) los resultados.", "Resultado listo"),
        ("8", "Sistema", "Genera el PDF con QR y avisa por correo al paciente y al médico.", "—"),
        ("9", "Paciente y médico", "Ven y descargan el informe; cualquiera puede verificarlo con el QR.", "—"),
    ], [1.2, 3.3, 9, 3.5])

    m.h1("Mensajes frecuentes")
    m.tabla("Mensajes del sistema y qué hacer", ["Mensaje", "Qué significa / qué hacer"], [
        ("«Revisa tu correo para confirmar tu cuenta»", "Aún no abriste el enlace de confirmación. Búscalo también en Spam."),
        ("«Correo o contraseña incorrectos»", "Revisa lo escrito o usa «¿Olvidaste tu contraseña?»."),
        ("«Demasiados intentos, espera un momento»", "Por seguridad se limita la cantidad de intentos. Espera un minuto."),
        ("«Ya existe una cuenta con ese DNI»", "Ya te registraste antes: usa «Ingresar» o recupera tu contraseña."),
        ("«El enlace no es válido o ya venció»", "Pide uno nuevo (los enlaces duran 24 horas; las invitaciones, 72)."),
        ("«Ese horario ya no está disponible»", "Otra persona lo reservó; elige otra hora."),
        ("«Tu pago fue observado»", "Revisa el motivo en el correo y vuelve a registrar el pago con los datos correctos."),
        ("«Sin conexión a internet»", "Revisa tu Wi-Fi o datos y pulsa Reintentar."),
    ], [7, 10])

    m.h1("Buenas prácticas")
    m.vinetas([
        "No compartas tu contraseña. El personal del laboratorio nunca te la pedirá.",
        "Cierra sesión en computadoras públicas (botón **Salir**). Si olvidaste hacerlo, usa **Cerrar otras sesiones** en Mi cuenta.",
        "Paga exactamente el monto indicado y escribe el código de tu cita como concepto.",
        "Personal: revisa siempre en la app del banco que el pago llegó antes de confirmarlo.",
        "Personal: valida con cuidado; un resultado validado no se puede cambiar.",
        "Para presentar tu resultado a terceros, entrega el **PDF**: lleva QR y código de verificación.",
    ])


def main():
    if shutil.which("soffice") is None:
        sys.exit("Falta LibreOffice (soffice) para convertir a PDF.")
    for titulo, desc, archivo, f in [
        ("Manual de instalación", "Cómo usar el aplicativo en la web, instalarlo en el celular, en una computadora y publicarlo en Microsoft Azure",
         "Manual_de_Instalacion_LabVirgen", manual_instalacion),
        ("Manual de configuración", "Variables, correo, microservicios, seguridad y ajustes del panel de administración",
         "Manual_de_Configuracion_LabVirgen", manual_configuracion),
        ("Manual de uso", "Guía paso a paso para pacientes, personal del laboratorio, médicos y administrador",
         "Manual_de_Uso_LabVirgen", manual_uso),
    ]:
        Manual(titulo, desc, archivo).guardar(f)


if __name__ == "__main__":
    main()
