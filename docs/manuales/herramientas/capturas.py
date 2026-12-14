"""
Lista de capturas de los manuales: qué página abrir, qué hacer y dónde dibujar los recuadros numerados.
La usa generar_manuales.py (--capturas). Las capturas se toman en la copia de demostración (labdemo).
"""
import json

CLAVE = "Demo#Lab2026"
PAC, PAC2 = "maria.quispe@ejemplo.pe", "lucia.choque@ejemplo.pe"
TEC, TEC2 = "luis.ccama@ejemplo.pe", "rosa.huanca@ejemplo.pe"
MED, ADM = "jorge.apaza@ejemplo.pe", "direccion@labvirgen.pe"

# Simula el aviso «se puede instalar» del navegador (en Chrome sin ventana no siempre llega)
INSTALABLE = ("(()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{};"
              "e.userChoice=Promise.resolve({outcome:'accepted'});window.dispatchEvent(e);return 1})()")


def clic_texto(texto, sel="button,a,tr,label,.lab-item", espera=1200):
    return {"js": f"(()=>{{const b=[...document.querySelectorAll({json.dumps(sel)})].find(e=>e.textContent.trim().includes({json.dumps(texto)})&&e.offsetParent);if(b){{b.scrollIntoView({{block:'center'}});b.click()}};return !!b}})()",
            "espera": espera}


def elegir(sel, valor, espera=600):
    """Cambia un <select> como lo haría la persona (React escucha el evento change)."""
    return {"js": f"(()=>{{const s=document.querySelector({json.dumps(sel)});if(!s)return false;const o=[...s.options].find(o=>o.value=={json.dumps(valor)}||o.text.includes({json.dumps(valor)}));"
                  f"Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set.call(s,o.value);s.dispatchEvent(new Event('change',{{bubbles:true}}));return o.text}})()",
            "espera": espera}


def m(n, sel, texto=None, lado=None, pad=None):
    d = {"n": n, "sel": sel}
    if texto: d["texto"] = texto
    if lado: d["lado"] = lado
    if pad is not None: d["pad"] = pad
    return d


def menu(n, texto):
    return m(n, "aside.side a, aside.side button", texto, "derecha", 2)


def escritorio(codigo_verif, id_correo):
    P = [{"pantalla": [1366, 768]}]
    # ---------------- Público ----------------
    P += [{"ir": "/", "espera": 3000}, {"js": INSTALABLE},
          {"captura": "pub_inicio", "marcas": [m(1, "header a.logo"), m(2, "nav.nav", lado="abajo"), m(3, "header .inst-app", lado="abajo"),
                                               m(4, "header a.btn", "Ingresar", "abajo"), m(5, "header a.btn", "Reservar", "abajo"),
                                               m(6, "section.m-hero a.btn", "Reservar análisis"), m(7, "section.m-hero a.btn", "Ver el proceso"),
                                               m(8, "button.chat-fab", lado="izquierda")]}]
    P += [{"ir": "/analisis", "espera": 2500},
          {"captura": "pub_analisis", "marcas": [m(1, "main input"), m(2, "main .chip, main .tt, main .seg", lado="abajo"),
                                                  m(3, "main div.row", lado="izquierda")]}]
    P += [{"ir": f"/verificar/{codigo_verif}", "espera": 2500},
          {"captura": "pub_verificar", "marcas": [m(1, "main input"), m(2, "main button", "Verificar"), m(3, "main div.verif", lado="izquierda")]}]
    P += [{"ir": "/", "espera": 2000}, {"clic": "button.chat-fab", "espera": 900}, clic_texto("¿Cómo puedo pagar?", "button", 1800),
          {"captura": "pub_chat", "sinScroll": True, "marcas": [m(1, ".chat .bub.yo", lado="izquierda"), m(2, ".chat .bub:not(.yo)", lado="izquierda"),
                                                              m(3, ".chat input, .chat textarea", lado="arriba")]}]
    P += [{"ir": "/ingresar", "espera": 2200},
          {"captura": "pub_ingresar", "marcas": [m(1, "main input[type=email]"), m(2, "main input[type=password]"), m(3, "main a", "Olvidaste"),
                                                  m(4, "main button.btn", "Ingresar"), m(5, "main a.lnk", "Regístrate")]}]
    P += [{"ir": "/registro", "espera": 2200},
          {"clic": "#rN"}, {"escribir": "Carlos Andrés"}, {"clic": "#rA"}, {"escribir": "Vargas Quispe"}, {"clic": "#rD"}, {"escribir": "74125896"},
          {"js": "(()=>{const i=document.querySelector('#rF');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,'1996-04-17');i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}));return 1})()"},
          clic_texto("Masculino", "label", 300), {"clic": "#rC"}, {"escribir": "951357468"}, {"clic": "#rE"}, {"escribir": "carlos.vargas@ejemplo.pe"},
          {"clic": "#rP"}, {"escribir": "Mi#Clave2026"}, {"clic": "#rP2"}, {"escribir": "Mi#Clave2026"},
          {"captura": "pub_registro", "completa": True, "marcas": [m(1, "#rN", lado="izquierda"), m(2, "#rD", lado="izquierda"), m(3, "#rF"),
                                                                    m(4, "label", "Masculino", "izquierda"), m(5, "#rC"), m(6, "#rE"),
                                                                    m(7, "#rP"), m(8, "#rP2"), m(9, "input[type=checkbox]", lado="izquierda", pad=6),
                                                                    m(10, "main button.btn", "Crear mi cuenta")]}]
    P += [{"ir": f"http://localhost:8025/view/{id_correo}", "espera": 2500}, {"captura": "correo_confirmar"}]

    # ---------------- Paciente ----------------
    P += [{"entrar": PAC}, {"ir": "/paciente", "espera": 2500}, {"js": INSTALABLE},
          {"captura": "pac_panel", "marcas": [menu(1, "Inicio"), menu(2, "Reservar"), menu(3, "Mi cuenta"), m(4, "main a.btn", "Nueva cita", "izquierda"),
                                               m(5, "div.card.next", lado="abajo"), m(6, "div.card.ready", lado="abajo"),
                                               m(7, "div.card.tcard h3", lado="derecha"), menu(8, "Instalar app"), menu(9, "Salir")]}]
    P += [clic_texto("VN-2612-0006", "tr", 1500),
          {"captura": "pac_detalle", "sinScroll": True, "marcas": [m(1, ".modal h3", lado="derecha"), m(2, ".modal .track, .modal ol, .modal ul", lado="izquierda"),
                                                                 m(3, ".modal button", "Pagar en línea", "arriba"), m(4, ".modal button", "Cancelar cita", "arriba")]}]
    P += [{"ir": "/paciente/reservar", "espera": 2500}, elegir("main select", "Hemograma completo"), elegir("main select", "Glucosa en ayunas"),
          clic_texto("Mié", "button.day", 700), clic_texto("8:30", "button.slot", 600),
          {"captura": "pac_reservar", "completa": True, "marcas": [m(1, "div.card.blk h3", "Análisis", "derecha"), m(2, "#cMed", lado="derecha"),
                                                                    m(3, "div.card.blk h3", "Dónde", "derecha"), m(4, "button.day.on", lado="abajo"),
                                                                    m(5, "button.slot.on", lado="abajo"), m(6, "div.card.blk h3", "pagar", "derecha"),
                                                                    m(7, "aside.card.sum", lado="izquierda"), m(8, "aside.card.sum button.b-red", lado="abajo")]}]
    for tab, nombre in [("Yape", "pac_pagar_yape"), ("Plin", "pac_pagar_plin"), ("Transferencia", "pac_pagar_transf")]:
        P += [{"ir": "/paciente", "espera": 2200}, clic_texto("Pagar en línea", "button", 1300), clic_texto(tab, "button.paytab", 800)]
        marcas = [m(1, ".paytabs, .modal button.paytab.on", lado="abajo"), m(2, ".pay-card, .pay-monto", lado="derecha"),
                  m(3, ".pay-qr img, .cp", lado="derecha"), m(4, "#pOp", lado="izquierda")]
        if tab == "Transferencia":
            marcas += [m(5, ".modal select", lado="izquierda"), m(6, ".modal label.up", lado="izquierda"), m(7, ".modal button.b-red", "Registrar", "izquierda")]
        else:
            marcas += [m(5, "#pCel", lado="izquierda"), m(6, ".modal label.up", lado="izquierda"), m(7, ".modal button.b-red", "Registrar", "izquierda")]
        P += [{"captura": nombre, "sinScroll": True, "marcas": marcas}]
    P += [{"ir": "/resultados/1", "espera": 3000},
          {"captura": "pac_informe", "marcas": [m(1, "main a", "Volver", "derecha"), m(2, "main a.btn", "Ver PDF", "abajo"), m(3, "main a.btn", "Descargar PDF", "abajo"),
                                                 m(4, "article.card.rep .rep-meta, article.card.rep header, article.card.rep > div", lado="izquierda"),
                                                 m(5, "article .an-name", lado="izquierda")]},
          {"captura": "pac_informe_fin", "js_previo": True, "bajar": 2600, "arriba": False}]
    P += [{"ir": "/cuenta", "espera": 2500},
          {"captura": "pac_cuenta", "completa": True, "marcas": [m(1, "div.card.pad h3", "Mis datos", "derecha"), m(2, "#cc", lado="izquierda"),
                                                                  m(3, "form.card.pad h3", lado="derecha"), m(4, "form.card.pad button.btn", lado="abajo"),
                                                                  m(5, "button", "Cerrar otras sesiones", "abajo"), m(6, "button", "Descargar mis datos", "abajo")]}]

    # ---------------- Personal ----------------
    P += [{"salir": True}, {"entrar": TEC}, {"ir": "/personal", "espera": 2800},
          {"captura": "per_agenda", "marcas": [menu(1, "Agenda"), menu(2, "Laboratorio"), menu(3, "Pagos"), menu(4, "Pacientes"),
                                                m(5, "main input.in[type=date], main input.in", lado="abajo"), m(6, "div.kpis", lado="abajo"),
                                                m(7, "button.chip", "Todas", "izquierda"), m(8, "table button.btn", "Validar", "izquierda"),
                                                m(9, "table button.btn", "Cargar resultados", "izquierda"), m(10, "table button.btn", "Iniciar análisis", "izquierda"),
                                                m(11, "table button.btn", "Recibir muestra", "izquierda")]}]
    P += [clic_texto("Recibir muestra", "table button", 1500),
          {"captura": "per_recibir", "sinScroll": True, "marcas": [m(1, ".modal h3", lado="derecha"), m(2, ".modal p", lado="izquierda"),
                                                                 m(3, ".modal button.btn", "Cobré", "izquierda"), m(4, ".modal button", "Volver", "derecha")]}]
    P += [{"ir": "/personal/laboratorio", "espera": 2500}, clic_texto("Pedro Huanca", ".lab-item", 1500),
          {"captura": "per_cargar", "marcas": [m(1, "div.lab-list", lado="abajo"), m(2, "button.lab-item.on", lado="derecha"),
                                                m(3, "div.lab-ed input.in", lado="izquierda"), m(4, "#obs", lado="arriba"),
                                                m(5, "div.lab-ed button.b-blue", lado="izquierda")]}]
    P += [{"ir": "/personal/pagos", "espera": 2500},
          {"captura": "per_pagos", "marcas": [m(1, "div.card.pago", lado="abajo"), m(2, "div.card.pago button", "Observar", "abajo"), m(3, "div.card.pago button", "Confirmar", "abajo")]}]
    P += [{"ir": "/personal/pacientes", "espera": 2500}, clic_texto("Quispe Flores", "tr", 1500),
          {"captura": "per_pacientes", "sinScroll": True, "marcas": [m(1, ".modal h3", lado="derecha"), m(2, ".modal table", lado="izquierda")]}]
    P += [{"salir": True}, {"entrar": TEC2}, {"ir": "/personal/laboratorio", "espera": 2500}, clic_texto("Lucía Choque", ".lab-item", 1500),
          {"captura": "per_validar", "marcas": [m(1, "button.lab-item.on", lado="derecha"), m(2, "div.lab-ed table, div.lab-ed .vals, div.lab-ed", lado="izquierda"),
                                                 m(3, "div.lab-ed button", "Devolver", "arriba"), m(4, "div.lab-ed button", "Validar", "arriba")]}]

    # ---------------- Médico ----------------
    P += [{"salir": True}, {"entrar": MED}, {"ir": "/medico", "espera": 2500},
          {"captura": "med_panel", "marcas": [menu(1, "Mis casos"), m(2, "main input", lado="abajo"), m(3, "div.card.kpi", lado="abajo"),
                                               m(4, "button.chip", "Todos", "izquierda"), m(5, "table a.btn", "Abrir", "izquierda")]}]

    # ---------------- Administrador ----------------
    P += [{"salir": True}, {"entrar": ADM}, {"ir": "/admin/usuarios", "espera": 2500},
          {"captura": "adm_usuarios", "marcas": [menu(1, "Usuarios"), menu(2, "Catálogo"), menu(3, "Auditoría"), menu(4, "Ajustes"),
                                                  m(5, "main button.btn", "Registrar médico", "abajo"), m(6, "main button.btn", "Registrar personal", "abajo"),
                                                  m(7, "main button.chip", "Todos", "izquierda"), m(8, "main input", lado="abajo"),
                                                  m(9, "table button", "Desactivar", "izquierda")]}]
    P += [clic_texto("Registrar médico", "main button", 1000),
          {"clic": "#uN"}, {"escribir": "Carmen Rosa"}, {"clic": "#uA"}, {"escribir": "Quispe Mamani"}, {"clic": "#uD"}, {"escribir": "45512378"},
          clic_texto("Femenino", ".modal label, .modal button", 300), {"clic": "#uE"}, {"escribir": "carmen.quispe@ejemplo.pe"},
          {"clic": "#uC"}, {"escribir": "951234567"}, {"clic": "#uCmp"}, {"escribir": "052417"}, elegir("#uEsp", "Pediatría"),
          {"captura": "adm_medico", "sinScroll": True, "marcas": [m(1, "#uN", lado="izquierda"), m(2, "#uD", lado="izquierda"), m(3, "#uE", lado="izquierda"),
                                                                m(4, "#uCmp", lado="izquierda"), m(5, "#uRne"), m(6, "#uEsp", lado="izquierda"),
                                                                m(7, ".modal button[type=submit], .modal button.b-red", lado="izquierda")]}]
    P += [{"ir": "/admin/usuarios", "espera": 2500}, clic_texto("Pacientes", "main button.chip", 1200),
          {"captura": "adm_pacientes", "marcas": [m(1, "main button.chip.on", lado="izquierda"), m(2, "table tr", "Sin verificar", "izquierda"),
                                                   m(3, "table button", "Reenviar", "abajo"), m(4, "table button", "Corregir", "abajo"), m(5, "table button", "Confirmar", "abajo")]}]
    P += [{"ir": "/admin/catalogo", "espera": 2500},
          {"captura": "adm_catalogo", "marcas": [m(1, "main button.btn", "Nuevo análisis", "abajo"), m(2, "table tbody tr", lado="izquierda"),
                                                  m(3, "table button", "Editar", "izquierda")]},
          clic_texto("Editar", "table button", 1200),
          {"captura": "adm_catalogo_editar", "sinScroll": True, "completa": False,
           "marcas": [m(1, ".modal input", lado="izquierda"), m(2, ".modal select, .modal input[type=number]", lado="izquierda"),
                      m(3, ".modal label, .modal .lbl, .modal h4", "Parámetros", "derecha"), m(4, ".modal button.b-red, .modal button[type=submit]", lado="izquierda")]}]
    P += [{"ir": "/admin/ajustes", "espera": 2500},
          {"captura": "adm_ajustes", "completa": True, "marcas": [m(1, "#yapeN", lado="izquierda"), m(2, "#yapeT", lado="izquierda"),
                                                                   m(3, "section.aj button.b-blue", "Guardar", "derecha"), m(4, "section.aj label", "Cambiar QR", "abajo"),
                                                                   m(5, "section.aj button", "Desactivar", "izquierda"), m(6, "section.aj h3", "Plin", "derecha"),
                                                                   m(7, "section.aj h3", "Transferencia", "derecha")]}]
    P += [{"ir": "/admin/auditoria", "espera": 2500},
          {"captura": "adm_auditoria", "marcas": [m(1, "main select", lado="abajo"), m(2, "main input", lado="abajo"),
                                                   m(3, "main button.btn", "Verificar integridad", "abajo"), m(4, "table.aud tbody tr", lado="izquierda")]},
          clic_texto("Verificar integridad", "main button", 2500), {"captura": "adm_integridad"}]

    # ---------------- Herramientas técnicas ----------------
    P += [{"ir": "http://localhost:8761/", "espera": 2500},
          {"captura": "tec_eureka", "completa": True, "marcas": [m(1, "table#instances, table", "MS-CITA-SERVICE", "izquierda")]},
          {"ir": "http://localhost:8084/doc/swagger-ui.html", "espera": 4500}, {"captura": "tec_swagger"},
          {"ir": "http://localhost:8025/", "espera": 2500}, {"captura": "tec_mailpit"}]
    return P


def movil():
    P = [{"pantalla": [390, 844], "movil": True}]
    P += [{"ir": "/", "espera": 2800}, {"js": INSTALABLE}, {"captura": "mov_inicio", "marcas": [m(1, "button.burger", lado="abajo")]},
          {"clic": "button.burger", "espera": 700}, {"captura": "mov_menu", "sinScroll": True, "marcas": [m(1, "nav .nav-inst", lado="arriba")]}]
    P += [{"entrar": PAC}, {"ir": "/paciente", "espera": 2500}, {"captura": "mov_panel", "marcas": [m(1, ".mtabs, nav.mtabs, .tabbar", lado="arriba")]},
          {"ir": "/paciente/reservar", "espera": 2500}, {"captura": "mov_reservar"},
          {"ir": "/resultados/1", "espera": 2800}, {"captura": "mov_informe"},
          {"ir": "/paciente", "espera": 2200}, clic_texto("Pagar en línea", "button", 1300), {"captura": "mov_pagar", "sinScroll": True},
          {"ir": "/offline.html", "espera": 1200}, {"captura": "mov_offline"}]
    return P


def iphone():
    # Mismo celular, pero el navegador se presenta como un iPhone: se ve la explicación para Safari.
    return [{"pantalla": [390, 844], "movil": True, "ua": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1"},
            {"ir": "/", "espera": 2800}, {"clic": "button.burger", "espera": 700}, clic_texto("Instalar", "nav button", 900),
            {"captura": "mov_iphone", "sinScroll": True}]


def publicado():
    return [{"pantalla": [1366, 768]}, {"ir": "/", "espera": 3500}, {"captura": "nube_inicio"}]
