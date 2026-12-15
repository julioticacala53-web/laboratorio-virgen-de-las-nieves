#!/usr/bin/env python3
"""Hoja de roles y flujo de una muestra (para la simulación con el equipo). Uso: python3 docs/estudio/generar_roles.py"""
import subprocess, sys, tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "manuales"))
import generar_manuales as gm   # noqa: E402

ARCHIVO = "Roles_y_Flujo_LabVirgen"


class Hoja(gm.Manual):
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
    r = t.add_run("LabVirgen: roles y flujo de una muestra"); r.bold = True; r.font.size = gm.Pt(18)
    m.p("Guía rápida para la simulación del sistema. Aplicativo: **" + gm.WEB + "**", centro=True)

    m.h1("Los roles del sistema")
    m.p("El sistema tiene **4 roles**. No hay un rol «recepcionista» aparte: recepción, caja y tecnólogo usan una cuenta de "
        "**Personal del laboratorio**. Se diferencian por el **cargo** que se escribe al crearlos, pero tienen los mismos permisos.")
    m.tabla("Roles y permisos", ["Rol", "Cómo obtiene su cuenta", "Qué puede hacer"], [
        ("Visitante (sin cuenta)", "—", "Ver el catálogo de análisis, usar el chat y verificar un informe escaneando su QR."),
        ("Paciente", "Se registra solo y confirma su correo.",
         "Reservar citas, pagar con Yape, Plin o transferencia subiendo el comprobante, ver el avance de su muestra y descargar su informe en PDF."),
        ("Personal (recepción, caja, tecnólogo)", "El administrador lo invita por correo (el enlace dura 72 horas).",
         "Verificar pagos, recibir la muestra, registrar resultados, validar los resultados que registró otro compañero y asignar el médico."),
        ("Médico", "El administrador lo invita por correo.", "Ver solo los casos que el laboratorio le asignó y sus informes, sin modificar nada."),
        ("Administrador (dirección)", "Ya viene creado en el sistema.",
         "Todo lo del personal, y además crear médicos y personal, desactivar cuentas, editar el catálogo, configurar los pagos y ver la auditoría."),
    ], [3.6, 4.6, 8.8], tam=9.5)

    m.h1("El flujo de una muestra, paso a paso")
    m.tabla("El recorrido en 5 etapas", ["1. Paciente", "2. Recepción", "3. Tecnólogo", "4. Validador", "5. Resultado"], [
        ("Reserva y paga", "Verifica el pago y recibe la muestra", "Registra los resultados",
         "Otro personal o el admin valida y publica", "El paciente y el médico descargan el PDF con QR"),
    ], [3.4, 3.4, 3.4, 3.4, 3.4], tam=9.5)
    m.tabla("Quién hace cada paso y en qué estado queda la cita", ["Paso", "Quién", "Estado de la cita"], [
        ("1. Reserva el análisis y elige cómo pagar", "Paciente", "Reservada"),
        ("2. Sube el comprobante de Yape, Plin o transferencia", "Paciente", "Reservada"),
        ("3. Aprueba el pago (o lo observa si está mal)", "Personal", "Reservada"),
        ("4. Recibe la muestra en la sede (si no pagó en línea, registra el cobro en sede)", "Personal", "Muestra recibida"),
        ("5. Asigna el médico, si el caso tiene uno (en cualquier momento)", "Personal o administrador", "—"),
        ("6. Pone la muestra en proceso", "Personal", "En análisis"),
        ("7. Registra los resultados", "Personal (tecnólogo)", "En validación"),
        ("8. Revisa y valida, o devuelve si algo está mal", "Otro personal o el administrador", "Resultado publicado"),
        ("9. Recibe el correo y descarga el informe con QR", "Paciente (y el médico asignado)", "—"),
    ], [8.6, 4.6, 3.8], tam=9.5)

    m.h1("Reglas importantes")
    m.vinetas([
        "**Doble verificación:** quien registra los resultados no puede validarlos; el sistema lo bloquea. Hacen falta dos cuentas "
        "de personal, o una de personal y la del administrador.",
        "**Sin pago no hay muestra:** para recibir la muestra, el pago debe estar aprobado o cobrarse en la sede.",
        "**Cancelar:** el paciente solo puede cancelar mientras la cita está «Reservada».",
        "**El médico solo ve lo que se le asigna:** si no le asignan el caso, no lo ve.",
        "**Todo queda registrado:** el administrador ve en Auditoría quién hizo cada paso y cuándo.",
    ])

    m.h1("Cuentas para la simulación")
    m.tabla("Quién hace de qué", ["N.°", "Cuenta", "Para qué sirve"], [
        ("1", "Paciente (con un correo real)", "Reservar, pagar, ver el avance y descargar el informe; le llegan los avisos."),
        ("2", "Personal 1", "Hacer de recepción y tecnólogo: aprobar el pago, recibir la muestra y registrar resultados."),
        ("3", "Personal 2", "Validar los resultados que registró el Personal 1."),
        ("4", "Médico", "Ver el caso que se le asigna."),
        ("5", "Administrador", "Crear las cuentas de personal y médico, y mostrar la auditoría al final."),
    ], [1.2, 5.2, 10.6], tam=9.5)


if __name__ == "__main__":
    Hoja("Roles y flujo", "", ARCHIVO).guardar(construir)
