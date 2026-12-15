#!/usr/bin/env python3
"""Arma un solo PDF para imprimir todo el proyecto de una vez, con carátula general, contenido y separadores.

Orden:
  Carátula general y contenido
  Separador 1  Producto de la II unidad (acta, EDT y diccionario, cronograma, costos por recurso)
  Separador 2  Informe de gestión complementario (interesados, BPMN con el caso 6, producto final)
  Separador 3  Manual de instalación
  Separador 4  Manual de configuración
  Separador 5  Manual de uso

Uso:  python3 docs/impresion/generar_documento_completo.py
También deja LabVirgen_Imprimir_Gestion_y_Separadores.pdf: todo menos los manuales, con sus separadores sueltos al final.
Primero regenera los documentos de docs/gestion y docs/manuales, para que el PDF tenga la última versión.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
DOCS = AQUI.parent
sys.path.insert(0, str(DOCS / "gestion"))
sys.path.insert(0, str(DOCS / "manuales"))

import generar_informe as GI           # noqa: E402
import generar_producto_u2 as PU       # noqa: E402

gm = GI.gm
SALIDA = AQUI / "LabVirgen_Documento_Completo_para_Imprimir.pdf"
FALTANTE = AQUI / "LabVirgen_Imprimir_Gestion_y_Separadores.pdf"


# ====================================================================== informe complementario
class Complemento(GI.Informe):
    """Toma del informe final solo lo que no está en el Producto II, con capítulos numerados de nuevo."""
    QUEDAN = {"Gestión de los interesados", "Modelado del proceso del laboratorio en BPMN 2.0",
              "Producto final del proyecto", "Recomendaciones y lecciones aprendidas", "Referencias"}

    def reiniciar(self):
        super().reiniciar()
        self.real, self.activo, self.cap, self.guardado = self.doc, True, 0, None

    def _apagar(self):
        if self.activo:
            self.guardado = (self.nfig, self.ntab, len(self.toc))
            self.doc = Document(); self._estilos(); self.activo = False

    def _encender(self):
        if not self.activo:
            self.doc = self.real
            self.nfig, self.ntab, n = self.guardado
            del self.toc[n:]
            self.activo = True

    def h1(self, texto, salto=True):
        if texto == "Introducción":
            self._presentacion(); self._apagar(); return
        if texto not in self.QUEDAN:
            self._apagar(); return
        self._encender()
        ultimo = self.doc.paragraphs[-1]._p
        if ultimo.pPr is None or ultimo.pPr.sectPr is None:   # tras una hoja horizontal ya hay página nueva
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        self.cap += 1; self.n1 = self.cap; self.n2 = self.n3 = 0
        t = f"{self.n1}. {texto.upper()}"
        self.doc.add_heading(t, level=1); self.toc.append((1, t))

    def _presentacion(self):
        self.doc.add_heading("PRESENTACIÓN", level=1); self.toc.append((1, "PRESENTACIÓN"))
        self.p("Este informe completa la gestión del proyecto **Portal Web del Laboratorio Clínico Virgen de las Nieves "
               "(LabVirgen)** desarrollada durante el semestre. El acta de constitución, el plan de gestión del alcance (EDT y "
               "diccionario), el cronograma y los costos por recurso están en el **Producto de la II unidad**; aquí se presentan "
               "las demás partes del trabajo:")
        self.tabla("Contenido de este informe", ["Capítulo", "Contenido", "Referencia"], [
            ("1", "Gestión de los interesados: registro, matriz poder-interés, RACI y plan de involucramiento", "PMBOK 6.ª ed., cap. 13"),
            ("2", "Modelado del proceso del laboratorio en BPMN 2.0 (AS-IS y TO-BE) y caso práctico 6", "BPMN 2.0.2 (OMG)"),
            ("3", "Producto final: el aplicativo web y móvil funcionando en la nube", "PMBOK 6.ª ed., 5.5"),
            ("4", "Recomendaciones y lecciones aprendidas", "PMBOK 6.ª ed., 4.4"),
        ], [2, 10.4, 4.6])

    def guardar(self, construir):
        destino = AQUI / f"{self.archivo}.docx"
        for pasada in (1, 2):
            self.reiniciar()
            construir(self)
            self._encender()
            self._escribir_indice()
            self.doc.save(destino)
            pdf = self._pdf(destino)
            if pasada == 1:
                self._leer_paginas(pdf)
        print(f"{destino.name}: {self.nfig} figuras, {self.ntab} tablas, {self._num_paginas(pdf)} páginas")
        return pdf

    def _pdf(self, docx):
        return a_pdf(docx)


def a_pdf(docx):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/perfil", "--headless", "--convert-to", "pdf",
                        "--outdir", str(docx.parent), str(docx)], check=True, capture_output=True, timeout=300)
    return docx.with_suffix(".pdf")


def paginas(pdf):
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    return int(next(l.split()[-1] for l in out.splitlines() if l.startswith("Pages:")))


# ====================================================================== carátula, contenido y separadores
AZUL = RGBColor(0x1F, 0x3A, 0x5F)


def parte(doc, texto, tam, negrita=True, color=None, antes=0, despues=6, centro=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centro else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(antes); p.paragraph_format.space_after = Pt(despues)
    r = p.add_run(texto); r.bold = negrita; r.font.size = Pt(tam)
    if color:
        r.font.color.rgb = color
    return p


def hojas_generales(partes):
    """Carátula general + contenido + un separador por parte, cada uno en su hoja."""
    m = gm.Manual("Documento completo del proyecto", "", "x")
    m.reiniciar()
    m.portada()                                     # la portada ya termina con salto de página
    d = m.doc
    parte(d, "CONTENIDO DEL DOCUMENTO", 16, color=AZUL, antes=6, despues=14)
    m.p("Este documento reúne, en el orden de presentación, toda la documentación del proyecto **LabVirgen: aplicativo web y "
        "móvil con arquitectura de microservicios para el Laboratorio Clínico Virgen de las Nieves**. Cada parte empieza con "
        "una hoja separadora y conserva su propia carátula, índice y numeración de páginas.")
    m.tabla("Partes del documento", ["Separador", "Documento", "Qué contiene", "Páginas"],
            [(str(i), t, c, str(n)) for i, (t, c, _, n) in enumerate(partes, 1)], [2.1, 4.6, 8.3, 2])
    m.p("El aplicativo funcionando está en **" + gm.WEB + "** y el código fuente en **" + gm.GIT + "**.")
    for i, (titulo, contenido, puntos, n) in enumerate(partes, 1):
        d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        parte(d, "", 12, antes=150, despues=0)
        parte(d, f"SEPARADOR {i}", 20, color=RGBColor(0x88, 0x88, 0x88), despues=10)
        parte(d, titulo.upper(), 26, color=AZUL, despues=18)
        p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run("─" * 30); r.font.color.rgb = AZUL; r.font.size = Pt(14)
        for punto in puntos:
            parte(d, punto, 13, negrita=False, despues=4)
    for sec in d.sections:                          # hojas sin número de página ni pie
        for zona in (sec.footer, sec.header, sec.first_page_footer, sec.first_page_header):
            for hijo in list(zona._element):
                zona._element.remove(hijo)
            zona._element.append(Document().add_paragraph()._p)
    d.save(AQUI / "hojas_generales.docx")
    return a_pdf(AQUI / "hojas_generales.docx")


# ====================================================================== armado
def main():
    print("Regenerando el Producto de la II unidad, el informe final y los manuales…")
    PU.main()
    GI.main()
    gm.main()

    comp = Complemento("Informe de gestión: interesados, BPMN y producto final",
                       "Gestión de interesados, modelado BPMN 2.0 con el caso práctico 6 y producto final.",
                       "Informe_Gestion_Complementario_LabVirgen").guardar(GI.construir)

    docs = [
        ("Producto de la II unidad", "Acta de constitución, plan de gestión del alcance (EDT y diccionario), cronograma y costos por recurso",
         ["Acta de constitución del proyecto", "Plan de gestión del alcance: EDT y diccionario de la EDT",
          "Plan de gestión del tiempo: cronograma", "Plan de gestión de costos: costos por recurso"],
         DOCS / "gestion" / "Producto_II_Unidad_Gestion_LabVirgen.pdf"),
        ("Informe de gestión complementario", "Gestión de interesados, modelado del proceso en BPMN 2.0 (con el caso práctico 6) y producto final",
         ["Gestión de los interesados", "Modelado del proceso en BPMN 2.0", "Caso práctico 6: evaluación de hipotecas",
          "Producto final en la nube"], comp),
        ("Manual de instalación", "Uso en la web y en el celular, instalación en una computadora y publicación en Microsoft Azure con Git",
         ["Usar el aplicativo en la web o en el celular", "Instalar en una computadora", "Publicar en Microsoft Azure"],
         DOCS / "manuales" / "Manual_de_Instalacion_LabVirgen.pdf"),
        ("Manual de configuración", "Variables, correo, microservicios, seguridad y ajustes del administrador",
         ["Variables del sistema", "Correo y microservicios", "Seguridad y ajustes del administrador"],
         DOCS / "manuales" / "Manual_de_Configuracion_LabVirgen.pdf"),
        ("Manual de uso", "Guía paso a paso para pacientes, personal del laboratorio, médicos y administrador",
         ["Pacientes", "Personal del laboratorio", "Médicos", "Administrador"],
         DOCS / "manuales" / "Manual_de_Uso_LabVirgen.pdf"),
    ]
    generales = hojas_generales([(t, c, p, paginas(f)) for t, c, p, f in docs])
    n_inicio = paginas(generales) - len(docs)        # carátula + contenido
    args = ["qpdf", "--empty", "--pages", str(generales), f"1-{n_inicio}"]
    for i, (*_, f) in enumerate(docs, 1):
        args += [str(generales), str(n_inicio + i), str(f), "1-z"]
    subprocess.run(args + ["--", str(SALIDA)], check=True)
    # Lo que falta imprimir cuando los manuales ya están impresos: gestión completa + separadores sueltos de los manuales
    args = ["qpdf", "--empty", "--pages", str(generales), f"1-{n_inicio}"]
    for i, (*_, f) in enumerate(docs, 1):
        args += [str(generales), str(n_inicio + i)] + ([str(f), "1-z"] if i <= 2 else [])
    subprocess.run(args + ["--", str(FALTANTE)], check=True)
    print(f"{FALTANTE.name}: {paginas(FALTANTE)} páginas")
    for x in ("hojas_generales.docx", "hojas_generales.pdf"):
        (AQUI / x).unlink(missing_ok=True)
    print(f"{SALIDA.name}: {paginas(SALIDA)} páginas")


if __name__ == "__main__":
    main()
