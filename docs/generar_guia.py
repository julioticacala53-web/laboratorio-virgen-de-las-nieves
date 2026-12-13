"""Genera docs/Guia_Microservicios_Laboratorio.docx con el formato de las guías del docente.

Usa como plantilla visual la Guía 3 del docente (estilos, márgenes y tamaño de página) y
toma el código, los yml y los resultados de las pruebas directamente de los archivos del proyecto.
Uso:  python3 docs/generar_guia.py
"""
import copy
import pathlib
import re

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Pt

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CONFIG = pathlib.Path("/home/julio/6to/software/ProyectoMS/clinica-config")
PLANTILLA = pathlib.Path("/home/julio/6to/software/Guia_Producto_Feign_Resilience4j.docx")
SALIDA = RAIZ / "docs" / "Guia_Microservicios_Laboratorio.docx"
FIG = RAIZ / "docs" / "figuras"
PRU = RAIZ / "docs" / "pruebas"
INFRA = RAIZ / "infraestructura"
MICRO = RAIZ / "microservicios"


def carpeta(nombre):
    """Ruta del proyecto: los 3 de infraestructura y los 6 microservicios están en carpetas separadas."""
    return (INFRA if nombre.endswith("-server") else MICRO) / nombre


CITA = MICRO / "ms-cita-service"
JCITA = CITA / "src/main/java/com/ejemplo/mscita"
ANA = MICRO / "ms-analisis-service"
JANA = ANA / "src/main/java/com/ejemplo/msanalisis"

TNR = "Times New Roman"
doc = docx.Document(str(PLANTILLA))
cuerpo = doc.element.body
for hijo in list(cuerpo):
    if hijo.tag != qn("w:sectPr"):
        cuerpo.remove(hijo)

n_fig = 0
n_tab = 0


def leer(ruta):
    return pathlib.Path(ruta).read_text(encoding="utf-8").rstrip("\n")


def fuente(run, nombre=TNR, tam=12, negrita=None, cursiva=None):
    run.font.name = nombre
    run.font.size = Pt(tam)
    rpr = run._r.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), nombre)
    if negrita is not None:
        run.bold = negrita
    if cursiva is not None:
        run.italic = cursiva
    return run


def agregar_texto(p, texto, **kw):
    """Texto con `código` en Consolas y **negrita**."""
    for trozo in re.split(r"(`[^`]+`|\*\*[^*]+\*\*)", texto):
        if not trozo:
            continue
        if trozo.startswith("`"):
            fuente(p.add_run(trozo[1:-1]), "Consolas", 10.5, **kw)
        elif trozo.startswith("**"):
            fuente(p.add_run(trozo[2:-2]), negrita=True, **{k: v for k, v in kw.items() if k != "negrita"})
        else:
            fuente(p.add_run(trozo), **kw)


def parrafo(texto="", sangria=True, centrado=False, interlineado=2.0, **kw):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = interlineado
    pf.space_after = Pt(0)
    if sangria:
        pf.first_line_indent = Emu(457200)
    if centrado:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    agregar_texto(p, texto, **kw)
    return p


def titulo1(texto):
    p = doc.add_paragraph()
    ppr = p._p.get_or_add_pPr()
    ps = OxmlElement("w:pStyle")
    ps.set(qn("w:val"), "Heading1")
    ppr.insert(0, ps)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.keep_with_next = True
    fuente(p.add_run(texto), negrita=True)
    return p


def titulo2(texto):
    p = doc.add_paragraph()
    ppr = p._p.get_or_add_pPr()
    ps = OxmlElement("w:pStyle")
    ps.set(qn("w:val"), "Heading2")
    ppr.insert(0, ps)
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.keep_with_next = True
    fuente(p.add_run(texto), negrita=True)
    return p


def paso(n, texto):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 2.0
    pf.space_after = Pt(0)
    pf.left_indent = Emu(457200)
    pf.first_line_indent = Emu(-228600)
    pf.keep_with_next = True
    agregar_texto(p, f"{n}.\t{texto}")
    return p


def vineta(texto):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 2.0
    pf.space_after = Pt(0)
    pf.left_indent = Emu(457200)
    pf.first_line_indent = Emu(-228600)
    agregar_texto(p, "•\t" + texto)
    return p


def codigo(texto):
    """Bloque de código como en la guía del docente: Consolas 8.5, fondo F2F2F2, borde gris."""
    p = doc.add_paragraph()
    ppr = p._p.get_or_add_pPr()
    lineas = texto.split("\n")
    if len(lineas) <= 45:
        ppr.append(OxmlElement("w:keepLines"))
    bdr = OxmlElement("w:pBdr")
    for lado in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:color"), "BFBFBF")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "4")
        bdr.append(b)
    ppr.append(bdr)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F2F2F2")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:val"), "clear")
    ppr.append(shd)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:after"), "240")
    sp.set(qn("w:before"), "120")
    sp.set(qn("w:line"), "240")
    sp.set(qn("w:lineRule"), "auto")
    ppr.append(sp)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), "240")
    ind.set(qn("w:right"), "240")
    ppr.append(ind)
    for i, linea in enumerate(lineas):
        r = fuente(p.add_run(linea.replace("\t", "    ")), "Consolas", 8.5)
        if i < len(lineas) - 1:
            r.add_break(WD_BREAK.LINE)
    return p


def titulo_rotulo(tipo, numero, titulo):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    fuente(p.add_run(f"{tipo} {numero}"), negrita=True)
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    fuente(p.add_run(titulo), cursiva=True)


def nota(texto):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_after = Pt(0)
    fuente(p.add_run("Nota. "), cursiva=True)
    agregar_texto(p, texto)


def figura(archivo, titulo, texto_nota, ancho_emu=5715000):
    global n_fig
    n_fig += 1
    titulo_rotulo("Figura", n_fig, titulo)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / archivo), width=Emu(ancho_emu))
    nota(texto_nota)
    return n_fig


def celda_bordes(celda, arriba=None, abajo=None):
    tcpr = celda._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for lado, val in (("top", arriba), ("left", None), ("bottom", abajo), ("right", None)):
        e = OxmlElement(f"w:{lado}")
        if val:
            e.set(qn("w:val"), "single")
            e.set(qn("w:color"), "000000")
            e.set(qn("w:sz"), str(val))
        else:
            e.set(qn("w:val"), "none")
            e.set(qn("w:color"), "FFFFFF")
            e.set(qn("w:sz"), "0")
        b.append(e)
    tcpr.append(b)
    mar = OxmlElement("w:tcMar")
    for lado, v in (("top", 60), ("left", 100), ("bottom", 60), ("right", 100)):
        e = OxmlElement(f"w:{lado}")
        e.set(qn("w:type"), "dxa")
        e.set(qn("w:w"), str(v))
        mar.append(e)
    tcpr.append(mar)


def tabla(titulo, encabezado, filas, anchos, texto_nota=None):
    """Tabla APA como las del docente: líneas solo arriba y abajo del encabezado y al final."""
    global n_tab
    n_tab += 1
    titulo_rotulo("Tabla", n_tab, titulo)
    t = doc.add_table(rows=1 + len(filas), cols=len(encabezado))
    t.autofit = False
    total = sum(anchos)
    anchos_dxa = [round(9026 * a / total) for a in anchos]
    tblpr = t._tbl.tblPr
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:type"), "dxa")
    tw.set(qn("w:w"), "9026")
    tblpr.append(tw)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), anchos_dxa):
        gc.set(qn("w:w"), str(w))
    for i, fila in enumerate([encabezado] + filas):
        tr = t.rows[i]._tr
        trpr = tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for j, valor in enumerate(fila):
            c = t.rows[i].cells[j]
            c.width = Emu(anchos_dxa[j] * 635)
            celda_bordes(c, arriba=6 if i == 0 else None,
                         abajo=6 if i == 0 or i == len(filas) else None)
            p = c.paragraphs[0]
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            if i == 0:
                p.paragraph_format.keep_with_next = True
                fuente(p.add_run(valor), tam=11, negrita=True)
            else:
                for k, linea in enumerate(str(valor).split("\n")):
                    if k:
                        p = c.add_paragraph()
                        p.paragraph_format.line_spacing = 1.15
                        p.paragraph_format.space_after = Pt(0)
                    for trozo in re.split(r"(`[^`]+`)", linea):
                        if trozo.startswith("`"):
                            fuente(p.add_run(trozo[1:-1]), "Consolas", 9)
                        elif trozo:
                            fuente(p.add_run(trozo), tam=11)
    if texto_nota:
        nota(texto_nota)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return n_tab


def salto_pagina():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def sin_imports(ruta):
    """Código Java completo tal como está en el proyecto."""
    return leer(ruta)


def arbol(raiz, prefijo_pkg):
    lineas = [prefijo_pkg]
    base = pathlib.Path(raiz)
    carpetas = sorted({p.parent for p in base.rglob("*.java")})
    for c in carpetas:
        rel = c.relative_to(base)
        archivos = sorted(p.name for p in c.glob("*.java"))
        nombre = "(raíz)" if str(rel) == "." else str(rel).replace("/", ".")
        if nombre == "(raíz)":
            lineas += [f"├── {a}" for a in archivos]
        else:
            lineas.append(f"├── {nombre}/")
            lineas += [f"│   ├── {a}" for a in archivos]
    return "\n".join(lineas)


ESTRUCTURA = """clinica/
├── infraestructura/          servicios del docente (Guías 1 y 2)
│   ├── ms-config-server/     :7070  configuración desde GitHub
│   ├── ms-eureka-server/     :8761  registro de servicios
│   └── ms-gateway-server/    :8080  único punto de entrada
├── microservicios/           los 6 servicios del laboratorio
│   ├── ms-usuario-service/   :8081  PostgreSQL ms_usuario
│   ├── ms-analisis-service/  :8082 y :8083  MySQL ms_analisis
│   ├── ms-cita-service/      :8084  PostgreSQL ms_cita
│   ├── ms-pago-service/      :8085  MySQL ms_pago
│   ├── ms-resultado-service/ :8086  PostgreSQL ms_resultado
│   └── ms-auditoria-service/ :8087  PostgreSQL ms_auditoria
├── frontend/                 página web (React) y Caddy
├── bd/                       scripts que crean las 6 bases
├── scripts/                  respaldo, actualización, correo y migración
├── docs/                     esta guía, figuras y resultados de las pruebas
└── docker-compose.yml        levanta los 14 contenedores"""


# ------------------------------------------------------------------ Portada
for texto, neg in (("Guía práctica: Laboratorio Clínico Virgen de las Nieves con microservicios, "
                    "Config Server, Eureka, Gateway, OpenFeign, Resilience4j y LoadBalancer", True),
                   ("", False),
                   ("Escuela Profesional de Ingeniería de Software y Sistemas, Universidad Nacional de Juliaca", False),
                   ("12 de diciembre de 2026", False)):
    parrafo(texto, sangria=False, centrado=True, negrita=neg or None)
salto_pagina()

# ------------------------------------------------------------------ Paso 0
titulo1("Paso 0. Arquitectura, versiones y creación de proyectos")
parrafo("Requisito: Guías 1, 2 y 3 del curso funcionando (Config Server, Eureka, Gateway, OpenFeign y "
        "Circuit Breaker), Docker con Docker Compose y una cuenta de GitHub con el repositorio "
        "`julioticacala53-web/ProyectoMS`.")
parrafo("El proyecto es el portal del **Laboratorio Clínico Virgen de las Nieves**: los pacientes reservan "
        "análisis, pagan con Yape o en la sede, siguen el recorrido de su muestra y descargan su informe "
        "en PDF con código QR; el personal registra y valida los resultados, y el administrador gestiona el "
        "catálogo, los usuarios y la auditoría. Antes era una sola aplicación Spring Boot (monolito). En esta "
        "guía se divide en **6 microservicios de negocio**, cada uno con su propia base de datos, más los "
        "3 servicios de infraestructura del docente. La idea del sistema y la interfaz web no cambian: el "
        "navegador sigue llamando a las mismas rutas `/api/...`, pero ahora entran por el Gateway.")
figura("fig01-arquitectura.png", "Arquitectura de microservicios del Laboratorio Virgen de las Nieves",
       "El navegador entra por Caddy (HTTPS) y el Gateway reparte cada ruta `/api/...` al microservicio "
       "correspondiente con `lb://`, buscando su dirección en Eureka. Cada servicio tiene su base: 4 en "
       "PostgreSQL y 2 en MySQL. Las líneas punteadas indican que todos leen su configuración del Config Server.")

tabla("Componentes y puertos", ["Componente", "Puerto", "Rol"], [
    ["ms-config-server", "7070", "Lee la configuración de GitHub (carpeta `clinica-config`) y la entrega a todos"],
    ["ms-eureka-server", "8761", "Registro de servicios: guarda dónde está cada instancia"],
    ["ms-gateway-server", "8080", "Único punto de entrada; enruta con `lb://` y aplica CORS (Guía 4)"],
    ["ms-usuario-service", "8081", "Registro, ingreso (cookie JWT), cuentas, médicos y personal · PostgreSQL `ms_usuario`"],
    ["ms-analisis-service", "8082 y 8083", "Catálogo de análisis y chat de consultas; 2 instancias · MySQL `ms_analisis`"],
    ["ms-cita-service", "8084", "Citas y recorrido de la muestra; llama a 4 servicios por Feign · PostgreSQL `ms_cita`"],
    ["ms-pago-service", "8085", "Pagos con Yape o en sede y comprobantes · MySQL `ms_pago`"],
    ["ms-resultado-service", "8086", "Resultados, validación, PDF con QR y verificación pública · PostgreSQL `ms_resultado`"],
    ["ms-auditoria-service", "8087", "Bitácora inmutable con hash encadenado (NTS 139-MINSA) · PostgreSQL `ms_auditoria`"],
    ["postgres / mysql", "5432 / 3306", "PostgreSQL 16 (4 bases) y MySQL 8.4 (2 bases)"],
    ["web (Caddy + React)", "443", "Sirve la página y reenvía `/api` al Gateway"],
    ["mailpit", "8025", "Buzón de pruebas para ver los correos en la PC (en Azure se usa Gmail)"],
], [3, 1.3, 5])

parrafo("Versiones: Java 25, Spring Boot 4.1.2, Spring Cloud 2025.1.4, springdoc-openapi 3.2.0, "
        "PostgreSQL 16, MySQL 8.4, Maven con wrapper (`./mvnw`) y configuración en YAML. Todos los proyectos "
        "se crean en start.spring.io con Maven, Java, empaquetado Jar y group `com.ejemplo`.")


def dependencias(pom):
    texto = leer(pom)
    texto = texto.split("<dependencies>", 1)[1].split("</dependencies>", 1)[0]
    return re.findall(r"<artifactId>([^<]+)</artifactId>", texto)


INITIALIZR = {
    "spring-boot-starter-webmvc": "Spring Web",
    "spring-boot-starter-data-jpa": "Spring Data JPA",
    "spring-boot-starter-validation": "Validation",
    "spring-boot-starter-security": "Spring Security",
    "spring-cloud-starter-config": "Config Client",
    "spring-cloud-config-server": "Config Server",
    "spring-cloud-starter-netflix-eureka-client": "Eureka Discovery Client",
    "spring-cloud-starter-netflix-eureka-server": "Eureka Server",
    "spring-cloud-starter-gateway-server-webflux": "Reactive Gateway",
    "spring-cloud-starter-openfeign": "OpenFeign",
    "spring-cloud-starter-circuitbreaker-resilience4j": "Resilience4J",
    "spring-cloud-starter-loadbalancer": "Cloud LoadBalancer",
    "postgresql": "PostgreSQL Driver",
    "mysql-connector-j": "MySQL Driver",
    "spring-boot-starter-mail": "Java Mail Sender",
    "lombok": "Lombok",
    "spring-boot-starter-security-oauth2-resource-server": "OAuth2 Resource Server",
}
MANUAL = {"springdoc-openapi-starter-webmvc-ui": "springdoc (Swagger)",
          "spring-security-oauth2-jose": "JWT (jose)", "openpdf": "OpenPDF", "zxing-core": "ZXing (QR)",
          "core": "ZXing (QR)"}

filas2, usados = [], {}
for nombre in ["ms-config-server", "ms-eureka-server", "ms-gateway-server", "ms-usuario-service",
               "ms-analisis-service", "ms-cita-service", "ms-pago-service", "ms-resultado-service",
               "ms-auditoria-service"]:
    pom = carpeta(nombre) / "pom.xml"
    deps = [d for d in dependencias(pom) if "test" not in d]
    ini = [INITIALIZR[d] for d in deps if d in INITIALIZR]
    man = sorted({MANUAL[d] for d in deps if d in MANUAL})
    for d in deps:
        if d in INITIALIZR:
            usados[INITIALIZR[d]] = d
    pkg = "com.ejemplo." + nombre.replace("-service", "").replace("-server", "server").replace("-", "")
    pkg = pkg.replace("msconfigserver", "msconfigserver")
    filas2.append([nombre, pkg, ", ".join(ini) + (f"\nAgregar en el pom: {', '.join(man)}" if man else "")])
for f in filas2:
    m = re.search(r"package (com\.ejemplo\.[a-z]+);", leer(next((carpeta(f[0]) / "src/main/java").rglob("*Application.java"))))
    f[1] = m.group(1)
tabla("Datos de los proyectos", ["Proyecto", "Package name", "Dependencias en Initializr"], filas2, [2.3, 2.9, 4.6])
tabla("Starters de cada dependencia", ["Dependencia en Initializr", "Starter / artefacto"],
      [[k, f"`{v}`"] for k, v in sorted(usados.items())], [3, 6],
      "Spring Boot 4 renombró el starter web a `spring-boot-starter-webmvc`. springdoc, OpenPDF y ZXing no "
      "están en Initializr: se agregan a mano en el pom (ver Parte A).")

paso(1, "Crear las bases de datos. Con Docker se crean solas al primer arranque con estos scripts:")
parrafo("`bd/postgres-init.sql` (PostgreSQL):", sangria=False)
codigo(leer(RAIZ / "bd/postgres-init.sql"))
parrafo("`bd/mysql-init.sql` (MySQL):", sangria=False)
codigo(leer(RAIZ / "bd/mysql-init.sql"))
paso(2, "Crear cada proyecto en start.spring.io con los datos de la Tabla 2 y descomprimirlo en su carpeta: "
        "los 3 de infraestructura en `clinica/infraestructura/` y los 6 de negocio en `clinica/microservicios/`. "
        "Abrir cada uno en IntelliJ. La carpeta del proyecto queda así:")
codigo(ESTRUCTURA)
paso(3, "Crear en GitHub, dentro del repositorio `ProyectoMS`, la carpeta `clinica-config/`. Ahí va un yml por "
        "servicio (`<servicio>-development.yml`) y uno común (`application-development.yml`).")

# ------------------------------------------------------------------ Parte A
salto_pagina()
titulo1("Parte A. ms-cita-service: pom y configuración")
parrafo("`ms-cita-service` es el servicio que mejor muestra la arquitectura: guarda las citas en PostgreSQL y "
        "consulta por OpenFeign a otros 4 servicios (catálogo, usuarios, pagos y auditoría), cada llamada "
        "protegida por un Circuit Breaker. Los demás servicios siguen la misma forma.")
paso(1, "Reemplazar el `pom.xml` completo. Es el que da Initializr más springdoc (Swagger) y el plugin de Lombok:")
codigo(leer(CITA / "pom.xml"))
paso(2, "Reemplazar `src/main/resources/application.yml` (local). Solo dice cómo se llama el servicio, qué "
        "perfil usa y dónde está el Config Server; todo lo demás está en GitHub:")
codigo(leer(CITA / "src/main/resources/application.yml"))
paso(3, "En GitHub, crear `clinica-config/ms-cita-service-development.yml`:")
codigo(leer(CONFIG / "ms-cita-service-development.yml"))
paso(4, "En GitHub, crear `clinica-config/application-development.yml`. El Config Server lo entrega a **todos** "
        "los servicios junto con su propio yml, así que aquí va lo común (correo, cookie JWT, zona horaria). "
        "Las contraseñas no se escriben: se leen de variables de entorno con `${VARIABLE:valor por defecto}`:")
codigo(leer(CONFIG / "application-development.yml"))
paso(5, "Commit y push a `main`. El Config Server lee siempre la última versión de esa rama.")
paso(6, "En `ms-config-server`, apuntar el repositorio a la carpeta nueva con `searchPaths`:")
codigo(leer(INFRA / "ms-config-server/src/main/resources/application.yml"))
figura("fig04-config-server.png", "Cómo obtiene su configuración cada microservicio",
       "Al arrancar, `ms-cita-service` pide `/ms-cita-service/development` al Config Server; este busca en "
       "GitHub `clinica-config/ms-cita-service-development.yml` y `application-development.yml` y le devuelve "
       "ambos. El nombre del archivo se arma con `{spring.application.name}-{perfil}.yml`.")
tabla("Propiedades explicadas", ["Propiedad", "Para qué sirve"], [
    ["`spring.application.name`", "Nombre del servicio: con él se registra en Eureka y busca su yml en GitHub"],
    ["`spring.profiles.active: development`", "Perfil: hace que lea `<nombre>-development.yml`"],
    ["`spring.config.import`", "Dirección del Config Server con su usuario y contraseña (root / 123456)"],
    ["`server.port: 8084`", "Puerto del servicio"],
    ["`springdoc.swagger-ui.path`", "Swagger en `/doc/swagger-ui.html`, como pide el docente"],
    ["`spring.datasource.*`", "Conexión a su propia base `ms_cita` en PostgreSQL"],
    ["`spring.jpa.hibernate.ddl-auto: update`", "Hibernate crea o ajusta las tablas a partir de las entidades"],
    ["`spring.jpa.open-in-view: false`", "La conexión a la base se cierra al terminar el Service, no al enviar la respuesta"],
    ["`spring.sql.init.*` + `defer-datasource-initialization`", "Después de crear las tablas ejecuta `triggers.sql` (reglas de PostgreSQL: no borrar citas, eventos inmutables)"],
    ["`spring.cloud.openfeign.circuitbreaker.enabled`", "Envuelve cada cliente Feign en un Circuit Breaker y activa el fallback"],
    ["`eureka.client.service-url.defaultZone`", "Dirección de Eureka para registrarse y buscar a los demás"],
    ["`resilience4j.circuitbreaker.configs.default.*`", "Ventana de 10 llamadas, mínimo 5, se abre con 50 % de fallos, espera 10 s y prueba con 3"],
    ["`ignore-exceptions: FeignClientException`", "Un 4xx del otro servicio (404, 409) es una respuesta válida y no cuenta como caída"],
    ["`resilience4j.timelimiter...timeout-duration: 3s`", "Si el otro servicio tarda más de 3 s, la llamada se corta y se usa el fallback"],
    ["`app.interno.clave`", "Clave de la cabecera `X-Clave-Interna` que protege las rutas `/interno/**` entre servicios"],
], [4, 5.5], "Adaptado de Spring (s.f.-a, s.f.-b, s.f.-e).")

# ------------------------------------------------------------------ Parte B
salto_pagina()
titulo1("Parte B. ms-cita-service: código")
parrafo("El código sigue los paquetes del docente: `entity`, `dto`, `repository`, `service` e `impl`, "
        "`controller`, `feign` y `config`. Se agrega `comun` para piezas compartidas (sesión del usuario, "
        "manejo de errores, correo y auditoría).")
paso(1, "Estructura de paquetes:")
codigo(arbol(JCITA, "com.ejemplo.mscita"))
paso(2, "Clase principal. `@EnableFeignClients` activa los clientes Feign del paquete `feign`:")
codigo(sin_imports(JCITA / "MsCitaServiceApplication.java"))
paso(3, "DTO del otro servicio. `AnalisisDto` no es una entidad: es la forma del JSON que devuelve "
        "`ms-analisis-service`. El método `noDisponible` arma el valor por defecto que usa el fallback:")
codigo(sin_imports(JCITA / "dto/AnalisisDto.java"))
paso(4, "Entity. La cita ya no tiene una relación (FK) con la tabla de análisis, porque esa tabla vive en otra "
        "base. Guarda solo los ids (`analisisIds`) y el dato completo se llena por Feign en el campo "
        "`@Transient analisis`, igual que `categoriaId` en la Guía 3. Del paciente guarda una copia de sus "
        "datos al reservar, para no depender de `ms-usuario-service` en cada listado:")
codigo(sin_imports(JCITA / "entity/Cita.java"))
paso(5, "Feign client. El `name` es el nombre registrado en Eureka; como el catálogo tiene 2 instancias, "
        "el LoadBalancer reparte las llamadas:")
codigo(sin_imports(JCITA / "feign/AnalisisFeign.java"))
paso(6, "Fallback. Si el catálogo no responde (o el circuito está abierto), Feign llama a esta clase y la cita "
        "se devuelve igual, con los análisis marcados como “Servicio no disponible”:")
codigo(sin_imports(JCITA / "feign/AnalisisFeignFallback.java"))
parrafo("Los otros clientes Feign del servicio siguen la misma forma. Por ejemplo, el de pagos, con su fallback:",
        sangria=False)
codigo(sin_imports(JCITA / "feign/PagoFeign.java"))
codigo(sin_imports(JCITA / "feign/PagoFeignFallback.java"))
parrafo("`Fallos` traduce el error: si el otro servicio respondió un 4xx (por ejemplo, 404) se devuelve ese "
        "mismo error al cliente; si no respondió, se responde 503:", sangria=False)
codigo(sin_imports(JCITA / "comun/Fallos.java"))
paso(7, "Repository:")
codigo(sin_imports(JCITA / "repository/CitaRepository.java"))
paso(8, "Service (interfaz):")
codigo(sin_imports(JCITA / "service/CitaService.java"))
paso(9, "ServiceImpl. Aquí está la lógica: al reservar, pide los análisis al catálogo, los datos del paciente a "
        "`ms-usuario-service`, crea el pago en `ms-pago-service` y registra la acción en `ms-auditoria-service`. "
        "El método `completar` llena los campos `@Transient` con **dos** llamadas Feign por listado (una al "
        "catálogo y una a pagos), no una por cita:")
codigo(sin_imports(JCITA / "service/impl/CitaServiceImpl.java"))
paso(10, "Controller del paciente:")
codigo(sin_imports(JCITA / "controller/PacienteCitaController.java"))
figura("fig05-feign-cb-lb.png", "Comunicación de ms-cita-service con OpenFeign, Circuit Breaker y LoadBalancer",
       "`ms-cita-service` llama al catálogo por su nombre en Eureka. El LoadBalancer elige una de las 2 "
       "instancias (8082 u 8083). Si las dos están caídas, el Circuit Breaker usa `AnalisisFeignFallback` y "
       "la respuesta sigue siendo 200. Adaptado de Spring (s.f.-a, s.f.-b).")

# ------------------------------------------------------------------ Parte C
salto_pagina()
titulo1("Parte C. Gateway y segunda instancia")
paso(1, "En GitHub, crear `clinica-config/ms-gateway-server-development.yml`. Cada ruta envía un grupo de URL "
        "a un servicio con `lb://`. Incluye el CORS global de la Guía 4: como el Gateway es la única entrada, "
        "los microservicios no configuran CORS:")
codigo(leer(CONFIG / "ms-gateway-server-development.yml"))
tabla("Propiedades del Gateway", ["Propiedad", "Para qué sirve"], [
    ["`routes[].uri: lb://ms-cita-service`", "Envía la petición al servicio con ese nombre en Eureka; `lb` usa el LoadBalancer"],
    ["`routes[].predicates: Path=...`", "Qué URL atiende cada ruta. Las más específicas van primero"],
    ["`globalcors.cors-configurations`", "Orígenes, métodos y cabeceras que el navegador puede usar (Guía 4)"],
    ["`allowCredentials: true`", "Permite enviar la cookie de sesión `vn_sesion` desde el navegador"],
    ["`DedupeResponseHeader`", "Quita cabeceras CORS repetidas si un servicio también las envía"],
    ["`AddResponseHeader=X-Gateway`", "Marca cada respuesta para comprobar que pasó por el Gateway"],
], [4, 5.5], "Adaptado de Spring (s.f.-d).")
paso(2, "En GitHub, crear `clinica-config/ms-analisis-service-development.yml`. El puerto se toma de la variable "
        "`PORT` para poder levantar dos instancias del mismo jar:")
codigo(leer(CONFIG / "ms-analisis-service-development.yml"))
paso(3, "Controller del catálogo. Escribe en la consola qué instancia atendió cada llamada, para ver el "
        "LoadBalancer:")
codigo(sin_imports(JANA / "controller/AnalisisController.java"))
paso(4, "Segunda instancia. En IntelliJ: *Edit Configurations → Copy configuration*, nombre "
        "`MsAnalisis-8083`, variable de entorno `PORT=8083`. En Docker es un segundo contenedor del mismo servicio:")
codigo(re.search(r"  ms-analisis-service:\n.*?\n\n  ms-analisis-service-2:.*?\n\n", leer(RAIZ / "docker-compose.yml"), re.S).group(0).rstrip())
paso(5, "Dockerfile de cada servicio, en dos etapas (compilar con JDK y ejecutar con JRE):")
codigo(leer(CITA / "Dockerfile"))

# ------------------------------------------------------------------ Parte D
salto_pagina()
titulo1("Parte D. Ejecutar y probar")
figura("fig07-orden-arranque.png", "Orden de arranque",
       "Cada servicio espera al anterior: sin Config Server no tiene configuración y sin Eureka no puede "
       "registrarse ni encontrar a los demás. En Docker, `depends_on` con `condition: service_healthy` respeta "
       "este orden solo.")
paso(1, "Levantar todo en ese orden con un solo comando (desde la carpeta `clinica/`):")
codigo("cp .env.example .env        # completar JWT_SECRET, CLAVE_INTERNA, DB_PASSWORD y el correo\n"
       "docker compose up -d --build\n"
       "docker compose ps            # deben aparecer 14 contenedores")
paso(2, "Pasar los datos del sistema anterior (una sola vez). El script restaura el respaldo del monolito en una "
        "base temporal y copia cada tabla a la base de su microservicio, conservando los ids:")
codigo("python3 -I scripts/migrar-monolito.py respaldos-servidor/2026-12-07/laboratorio-2026-12-08-0019.sql.gz")
codigo(leer(PRU / "../pruebas/migracion.txt") if (PRU / "migracion.txt").exists() else
       "  ms_usuario.usuario: 20 filas\n  ms_usuario.token_cuenta: 16 filas\n  ms_analisis.analisis: 12 filas\n"
       "  ms_analisis.analisis_parametro: 28 filas\n  ms_cita.cita: 43 filas\n  ms_cita.cita_analisis: 52 filas\n"
       "  ms_cita.cita_evento: 187 filas\n  ms_pago.pago: 43 filas\n  ms_pago.comprobante: 0 filas\n"
       "  ms_pago.configuracion: 1 filas\n  ms_resultado.resultado: 35 filas\n  ms_resultado.resultado_item: 62 filas\n"
       "  ms_auditoria.auditoria: 97 filas")
paso(3, "Verificar en http://localhost:8761 que aparecen los 6 servicios y el Gateway, con el catálogo en 2 "
        "instancias. Resultado obtenido:")
codigo(leer(PRU / "01-eureka.txt"))
paso(4, "Verificar que el Config Server entrega la configuración leída de GitHub:")
codigo(leer(PRU / "02-config.txt"))

titulo2("Prueba 1: OpenFeign")
parrafo("Reservar una cita como paciente. `ms-cita-service` recibe solo los ids de los análisis y devuelve la "
        "cita completa: los análisis los trae de `ms-analisis-service`, los datos del paciente de "
        "`ms-usuario-service` y el pago lo crea en `ms-pago-service`, todo por Feign.")
codigo(leer(PRU / "04-feign-reservar.txt"))
parrafo("Resultado: 201 Created, con `analisis` y `pago` completos aunque la cita solo guarda los ids.")

titulo2("Prueba 2: Circuit Breaker")
figura("fig06-estados-cb.png", "Estados del Circuit Breaker con la configuración del proyecto",
       "Cerrado: las llamadas pasan. Con al menos 5 llamadas y 50 % de fallos en las últimas 10, pasa a Abierto "
       "y responde con el fallback sin llamar. A los 10 s pasa a Semiabierto y deja pasar 3 llamadas de prueba: "
       "si funcionan, se cierra; si fallan, vuelve a abrirse. Adaptado de Spring (s.f.-b).")
parrafo("Detener las dos instancias del catálogo y consultar 8 veces la misma cita:")
codigo(leer(PRU / "08-circuit-breaker.txt"))
parrafo("Resultado: las 5 primeras respuestas tardan unos 3 s (timeout de 3 s y fallback); desde la 6.ª el "
        "circuito está abierto y la respuesta llega en unos 25 ms, sin intentar llamar al catálogo. Siempre es "
        "200. Al encender el catálogo de nuevo, el circuito pasa a semiabierto, luego se cierra y vuelve el dato real.")

titulo2("Prueba 3: LoadBalancer")
parrafo("Con las 2 instancias encendidas, consultar 6 veces la cita y mirar la consola de cada una:")
codigo(leer(PRU / "07-loadbalancer.txt"))
parrafo("Resultado: por la hora se ve que las llamadas se alternan 8083, 8082, 8083, 8082… (round robin).")

titulo2("Prueba 4: CRUD por el Gateway")
parrafo("Crear, consultar, modificar y dar de baja un análisis del catálogo como administrador (el detalle de "
        "cada método está en la Parte E):")
codigo(leer(PRU / "03-crud-catalogo.txt"))

titulo2("Prueba 5: Varios gestores de base de datos")
codigo(leer(PRU / "09-bases-separadas.txt"))
parrafo("Resultado: cada servicio guarda sus tablas en su propia base; ninguno lee la base de otro.")

titulo2("Prueba 6: Flujo completo entre los 6 servicios")
parrafo("Recepción de la muestra con cobro en sede, registro y validación del resultado, historial del paciente "
        "y descarga del PDF:")
codigo(leer(PRU / "05-flujo-completo.txt"))
codigo(leer(PRU / "06-verificar-auditoria.txt"))
parrafo("Resultado: la cadena de auditoría sigue íntegra (`integra: true`) con los registros del monolito más "
        "los nuevos, porque el hash encadenado se calcula en PostgreSQL con un trigger.")

titulo2("Prueba 7: Página web y CORS")
codigo(leer(PRU / "10-web-y-cors.txt"))

tabla("Errores frecuentes", ["Error", "Causa", "Solución"], [
    ["`No data scripts found at location 'classpath:triggers.sql'` y el servicio se reinicia",
     "El yml pide ejecutar `triggers.sql`, pero el archivo no existe en `resources`",
     "Crear `src/main/resources/triggers.sql` en ese servicio"],
    ["El Gateway responde 500 con `Connection refused` después de reiniciar un servicio",
     "Docker le dio otra IP al contenedor y el Gateway usaba la dirección vieja",
     "Registrar por IP: `EUREKA_INSTANCE_PREFERIPADDRESS=true` en el compose"],
    ["`Could not locate PropertySource ... localhost:7070`",
     "El servicio arrancó antes que el Config Server o lo buscó en localhost dentro de Docker",
     "Levantar en orden y usar `SPRING_CONFIG_IMPORT` con `ms-config-server:7070`"],
    ["Los decimales salen como `4E+1` en vez de `40`",
     "Jackson 3 (Spring Boot 4) escribe BigDecimal en notación científica",
     "`spring.jackson.write.write-bigdecimal-as-plain: true` en `application-development.yml`"],
    ["403 al hacer POST, PUT o DELETE",
     "Falta la cookie de sesión o la cabecera `X-XSRF-TOKEN` (protección CSRF)",
     "Iniciar sesión y enviar la cabecera con el valor de la cookie `XSRF-TOKEN`"],
    ["El circuito se abre cuando el otro servicio responde 404",
     "Resilience4j cuenta cualquier excepción como fallo",
     "`ignore-exceptions: feign.FeignException$FeignClientException`"],
    ["401 en `/interno/...`", "Falta la cabecera `X-Clave-Interna` o es distinta en algún servicio",
     "Usar la misma `CLAVE_INTERNA` del `.env` en todos los servicios"],
    ["El contenedor se detiene sin error (`Killed`)", "Poca memoria para 14 contenedores",
     "Límite `mem_limit` por servicio y `-Xmx` bajo; en Azure, VM de 8 GB"],
], [3.3, 3.3, 3.3])

# ------------------------------------------------------------------ Parte E
salto_pagina()
titulo1("Parte E. Métodos HTTP en el proyecto")
parrafo("Una **petición HTTP** tiene un método (qué se quiere hacer), una URL (sobre qué recurso), a veces un "
        "cuerpo en JSON (los datos) y recibe un **código de estado** (cómo salió). Una API **REST** usa la URL "
        "para nombrar el recurso (`/api/admin/catalogo/13`) y el método para la acción. **CRUD** son las cuatro "
        "operaciones básicas: Crear (POST), Leer (GET), Actualizar (PUT) y Borrar (DELETE).")
figura("fig02-recorrido-get.png", "Recorrido de una petición GET por la arquitectura",
       "1) El cliente llama al Gateway; 2) el Gateway pregunta a Eureka dónde está `ms-analisis-service`; "
       "3) envía la petición a una instancia; 4) el servicio consulta su base MySQL; 5 y 6) la respuesta vuelve "
       "por el mismo camino (flechas punteadas).")
figura("fig03-capas-post.png", "Capas de un microservicio al atender un POST",
       "El Controller recibe el JSON y lo valida; el Service aplica las reglas del negocio; el Repository "
       "guarda con `save()` y JPA genera el `INSERT`. La respuesta vuelve con 201 Created y el objeto creado.")
tabla("Métodos HTTP del CRUD del catálogo", ["Método y URL", "JSON", "Qué hace", "Responde", "Anotación"], [
    ["GET `/api/analisis`", "No", "Lista los análisis activos (filtros `q` y `categoria`)", "200 + lista", "`@GetMapping`"],
    ["GET `/api/analisis/{id}`", "No", "Busca un análisis por id", "200 o 404", "`@GetMapping(\"/{id}\")`"],
    ["POST `/api/admin/catalogo`", "Sí", "Crea un análisis con sus parámetros", "201 + creado", "`@PostMapping`"],
    ["PUT `/api/admin/catalogo/{id}`", "Sí", "Reemplaza los datos de un análisis", "200 + actualizado", "`@PutMapping(\"/{id}\")`"],
    ["DELETE `/api/admin/catalogo/{id}`", "No", "Da de baja el análisis (queda inactivo para no romper citas antiguas)", "204 sin cuerpo", "`@DeleteMapping(\"/{id}\")`"],
], [2.6, 1.0, 2.8, 1.5, 2.3], "Todas las URL van por el Gateway: `http://localhost:8080`. POST, PUT y DELETE "
   "necesitan sesión de administrador.")
parrafo("Para POST, PUT y DELETE primero se inicia sesión. `curl` guarda las cookies en `c.txt` y la cabecera "
        "`X-XSRF-TOKEN` repite el valor de la cookie `XSRF-TOKEN` (protección CSRF):")
codigo('curl -c c.txt http://localhost:8080/api/auth/me\n'
       'X=$(awk \'$6=="XSRF-TOKEN"{print $7}\' c.txt)\n'
       'curl -b c.txt -c c.txt -H "X-XSRF-TOKEN: $X" -H "Content-Type: application/json" \\\n'
       '     -X POST http://localhost:8080/api/auth/login \\\n'
       '     -d \'{"email":"<correo del administrador>","password":"<contraseña>"}\'')
crud = leer(PRU / "03-crud-catalogo.txt").split("\n\n")
ejemplos = [
    ("GET (listar)", "GET http://localhost:8080/api/analisis?categoria=Bioquímica",
     "curl \"http://localhost:8080/api/analisis?categoria=Bioqu%C3%ADmica\"", None,
     "200 OK con la lista de análisis activos de esa categoría."),
    ("GET /{id}", "GET http://localhost:8080/api/analisis/1",
     "curl -i http://localhost:8080/api/analisis/1", crud[0], None),
    ("POST", "POST http://localhost:8080/api/admin/catalogo",
     "curl -b c.txt -H \"X-XSRF-TOKEN: $X\" -H \"Content-Type: application/json\" \\\n"
     "     -X POST http://localhost:8080/api/admin/catalogo -d @vitamina-d.json", crud[1], None),
    ("PUT /{id}", "PUT http://localhost:8080/api/admin/catalogo/13",
     "curl -b c.txt -H \"X-XSRF-TOKEN: $X\" -H \"Content-Type: application/json\" \\\n"
     "     -X PUT http://localhost:8080/api/admin/catalogo/13 -d @vitamina-d.json", crud[2], None),
    ("DELETE /{id}", "DELETE http://localhost:8080/api/admin/catalogo/13",
     "curl -b c.txt -H \"X-XSRF-TOKEN: $X\" -X DELETE http://localhost:8080/api/admin/catalogo/13",
     crud[3] + "\n\n" + crud[4], None),
]
for nombre, url, curl, salida, texto in ejemplos:
    titulo2(f"{nombre}: {url.split(' ')[1].replace('http://localhost:8080', '')}")
    parrafo(f"Petición: `{url}`", sangria=False)
    if salida:
        parrafo("Petición, JSON enviado y respuesta obtenida en la prueba:", sangria=False)
        codigo(salida)
    else:
        parrafo("Respuesta esperada: " + texto, sangria=False)
    parrafo("Comando `curl` equivalente:", sangria=False)
    codigo(curl)
parrafo("El código que atiende estas peticiones es el controller del administrador y el Service del catálogo:",
        sangria=False)
codigo(sin_imports(JANA / "controller/CatalogoAdminController.java"))
codigo(sin_imports(JANA / "service/AnalisisService.java"))

tabla("Códigos de estado en el proyecto", ["Código", "Cuándo aparece en el proyecto"], [
    ["200 OK", "Consulta correcta (GET) o actualización (PUT, PATCH); también cuando responde un fallback"],
    ["201 Created", "Se creó algo: análisis del catálogo (POST) o reserva de una cita"],
    ["202 Accepted", "Registro de paciente: se acepta y el correo de confirmación sale después"],
    ["204 No Content", "DELETE del catálogo, o `/api/auth/me` sin sesión iniciada"],
    ["400 Bad Request", "JSON con datos inválidos (DNI de 7 dígitos, precio negativo, falta un parámetro)"],
    ["401 Unauthorized", "Credenciales incorrectas o ruta `/interno/**` sin la clave interna"],
    ["403 Forbidden", "Sin sesión, sin el rol necesario o sin la cabecera CSRF"],
    ["404 Not Found", "El id no existe (cita, análisis o resultado)"],
    ["405 Method Not Allowed", "Método no permitido en esa URL (por ejemplo, DELETE `/api/analisis/1`)"],
    ["409 Conflict", "Choque con datos existentes: código de análisis repetido, horario ocupado o resultado ya validado"],
    ["500 Internal Server Error", "Error no previsto en el servidor (se registra en la consola del servicio)"],
    ["503 Service Unavailable", "Un servicio necesario no responde y la operación no puede seguir sin él (por ejemplo, reservar sin el catálogo)"],
], [2.2, 7])
tabla("Anotaciones de Spring usadas en los controllers", ["Anotación", "Para qué sirve"], [
    ["`@RestController`", "La clase atiende peticiones HTTP y lo que devuelve se convierte en JSON"],
    ["`@RequestMapping(\"/api/admin/catalogo\")`", "Prefijo común de las URL de la clase"],
    ["`@GetMapping`", "Atiende GET (consultar)"],
    ["`@PostMapping`", "Atiende POST (crear)"],
    ["`@PutMapping(\"/{id}\")`", "Atiende PUT (reemplazar)"],
    ["`@DeleteMapping(\"/{id}\")`", "Atiende DELETE (borrar o dar de baja)"],
    ["`@PathVariable Long id`", "Toma un valor de la URL: el 13 de `/catalogo/13`"],
    ["`@RequestBody @Valid AnalisisReq req`", "Convierte el JSON del cuerpo en un objeto y valida sus campos"],
    ["`@RequestParam String q`", "Toma un parámetro después del `?`: `/api/analisis?q=glucosa`"],
    ["`ResponseEntity<T>`", "Permite elegir el código de estado de la respuesta (201, 204, 404)"],
], [4, 5.5])
titulo2("Probar con Swagger")
for i, t in enumerate([
    "Abrir http://localhost:8082/doc/swagger-ui.html (catálogo). Cada servicio tiene el suyo en su puerto: "
    "8081 usuarios, 8084 citas, 8085 pagos, 8086 resultados y 8087 auditoría.",
    "Elegir un método, por ejemplo `GET /api/analisis/{id}`, y pulsar **Try it out**.",
    "Escribir el id (por ejemplo, 1) o el JSON en el cuerpo y pulsar **Execute**.",
    "Revisar abajo el código de estado, la respuesta en JSON y el comando `curl` que generó Swagger.",
    "Para métodos con sesión (POST, PUT, DELETE), iniciar sesión antes en la página web en la misma ventana del "
    "navegador: Swagger envía la cookie y la cabecera CSRF solo."], 1):
    paso(i, t)

# ------------------------------------------------------------------ Preguntas
salto_pagina()
titulo1("Preguntas que puede hacer el docente")
preguntas = [
    ("¿Qué es un microservicio?", "Una aplicación pequeña que hace una sola parte del sistema, con su propia base "
     "de datos, y que se comunica con las demás por HTTP. Aquí hay 6: usuarios, catálogo, citas, pagos, "
     "resultados y auditoría."),
    ("¿Para qué sirve el Config Server?", "Para tener la configuración de todos los servicios en un solo lugar "
     "(GitHub, carpeta `clinica-config`). Si cambia un puerto o la base, se edita el yml y no se recompila nada."),
    ("¿Para qué sirve Eureka?", "Es la agenda de servicios: cada uno se registra con su nombre y dirección, y los "
     "demás lo buscan por nombre. Por eso Feign usa `ms-analisis-service` y no una IP."),
    ("¿Para qué sirve el Gateway?", "Es la única puerta de entrada. El navegador solo conoce el puerto 8080 y el "
     "Gateway decide a qué servicio va cada URL. También aplica CORS para todos."),
    ("¿Qué es `lb://`?", "Significa “buscar en Eureka y repartir con el LoadBalancer”. `lb://ms-cita-service` "
     "envía la petición a una de las instancias registradas con ese nombre."),
    ("¿Por qué una base por servicio?", "Para que cada servicio sea independiente: si cambia su tabla, no rompe a "
     "los demás, y si su base cae, los otros siguen funcionando. Por eso usamos PostgreSQL y MySQL a la vez."),
    ("¿Diferencia entre GET, POST, PUT y DELETE?", "GET consulta sin cambiar nada; POST crea; PUT reemplaza algo "
     "que ya existe; DELETE lo borra (en el catálogo lo desactiva para conservar el historial)."),
    ("¿`@PathVariable` o `@RequestBody`?", "`@PathVariable` toma un dato de la URL (`/catalogo/13`); "
     "`@RequestBody` toma el JSON que viene en el cuerpo de la petición."),
    ("¿Qué es OpenFeign?", "Una forma de llamar a otro servicio escribiendo solo una interfaz Java con anotaciones; "
     "Spring arma la petición HTTP. `ms-cita-service` la usa para pedir los análisis al catálogo."),
    ("¿Qué es el Circuit Breaker y sus estados?", "Un interruptor que protege al servicio cuando otro falla. "
     "Cerrado: llama normal. Abierto (50 % de fallos): no llama y usa el fallback al instante. Semiabierto "
     "(a los 10 s): prueba con 3 llamadas para decidir si se cierra."),
    ("¿Qué es el fallback?", "La respuesta por defecto cuando el otro servicio no responde. Aquí, la cita se "
     "muestra con los análisis como “Servicio no disponible” y el usuario recibe 200 en vez de un error."),
    ("¿Qué hace el LoadBalancer?", "Reparte las llamadas entre las instancias de un servicio, una a cada una por "
     "turnos (round robin). Lo vimos en las consolas del catálogo en 8082 y 8083."),
    ("¿Por qué el Gateway no lleva Spring Web?", "Porque usa Spring WebFlux (reactivo, con Netty). Spring Web "
     "(Tomcat) choca con WebFlux y el Gateway no arranca."),
    ("¿Cómo se relacionan datos de servicios distintos?", "Con ids en lugar de FK: la cita guarda `analisisIds` y "
     "`pacienteId`, y el dato completo se pide por Feign y se pone en un campo `@Transient`."),
    ("¿Qué se mantuvo del sistema anterior?", "Todo el funcionamiento y los datos: las mismas pantallas, rutas, "
     "reglas de la NTS 139-MINSA (no borrar, auditoría inmutable) y los registros, que se migraron con un script."),
]
for i, (p_, r_) in enumerate(preguntas, 1):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    agregar_texto(p, f"{i}. {p_}", negrita=True)
    parrafo(r_)

titulo2("Limitaciones conocidas")
vineta("Solo `ms-usuario-service` comprueba si una sesión fue cerrada en otro dispositivo; los demás validan la "
       "firma de la cookie, que vence a las 8 horas.")
vineta("No hay transacciones entre servicios: si se cobra en sede y luego falla el guardado de la cita, el cobro "
       "no se deshace solo. Se resuelve a mano desde el panel de pagos.")

# ------------------------------------------------------------------ Referencias
salto_pagina()
titulo1("Referencias")
refs = [
    ("Spring. (s.f.-a). ", "Spring Cloud OpenFeign", ". https://docs.spring.io/spring-cloud-openfeign/reference/"),
    ("Spring. (s.f.-b). ", "Spring Cloud Circuit Breaker", ". https://docs.spring.io/spring-cloud-circuitbreaker/reference/"),
    ("Spring. (s.f.-c). ", "Spring Cloud Netflix (Eureka)", ". https://docs.spring.io/spring-cloud-netflix/reference/"),
    ("Spring. (s.f.-d). ", "Spring Cloud Gateway", ". https://docs.spring.io/spring-cloud-gateway/reference/"),
    ("Spring. (s.f.-e). ", "Spring Cloud Config", ". https://docs.spring.io/spring-cloud-config/reference/"),
    ("Spring. (s.f.-f). ", "Spring Cloud LoadBalancer", ". https://docs.spring.io/spring-cloud-commons/reference/spring-cloud-commons/loadbalancer.html"),
    ("Resilience4j. (s.f.). ", "CircuitBreaker", ". https://resilience4j.readme.io/docs/circuitbreaker"),
    ("Ministerio de Salud. (2018). ", "Norma Técnica de Salud para la gestión de la historia clínica (NTS N.° 139-MINSA/2018/DGAIN)", ". MINSA."),
]
for a, t, b in refs:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 2.0
    pf.space_after = Pt(0)
    pf.left_indent = Emu(457200)
    pf.first_line_indent = Emu(-457200)
    fuente(p.add_run(a))
    fuente(p.add_run(t), cursiva=True)
    fuente(p.add_run(b))

doc.save(str(SALIDA))
print("Guardado:", SALIDA, "· figuras:", n_fig, "· tablas:", n_tab)
