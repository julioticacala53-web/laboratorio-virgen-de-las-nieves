#!/usr/bin/env python3
"""
Migración única: copia los datos del portal monolítico (respaldo pg_dump) a las 6 bases de los microservicios.

    docker compose up -d                # los servicios crean sus tablas (ddl-auto: update)
    python3 -I scripts/migrar-monolito.py respaldos-servidor/AAAA-MM-DD/laboratorio-XXXX.sql.gz

- Restaura el respaldo en una base temporal "monolito" del contenedor postgres.
- PostgreSQL → PostgreSQL (usuario, cita, resultado, auditoria) con \\copy.
- PostgreSQL → MySQL (analisis, pago) generando INSERT.
- Conserva los ids (las referencias entre servicios siguen valiendo) y la cadena de hashes de la auditoría.
- Solo se ejecuta sobre bases recién creadas: se detiene si ya hay citas o pacientes.
"""
import gzip
import os
import pathlib
import subprocess
import sys

DB_PASSWORD = os.environ.get("DB_PASSWORD") or "123456"


def ejecutar(cmd, entrada=None, texto=True):
    r = subprocess.run(cmd, input=entrada, capture_output=True, text=texto)
    if r.returncode != 0:
        err = r.stderr if texto else r.stderr.decode(errors="replace")
        sys.exit(f"Error en {' '.join(cmd[:6])}...:\n{err}")
    return r.stdout


def psql(db, *sql, entrada=None):
    cmd = ["docker", "exec", "-i", "postgres", "psql", "-U", "postgres", "-d", db, "-v", "ON_ERROR_STOP=1", "-At", "-F", "\t"]
    for s in sql:
        cmd += ["-c", s]
    return ejecutar(cmd, entrada)


def mysql(db, entrada):
    return ejecutar(["docker", "exec", "-i", "-e", f"MYSQL_PWD={DB_PASSWORD}", "mysql", "mysql", "-uroot", "--default-character-set=utf8mb4", db], entrada)


def columnas_pg(db, tabla):
    filas = psql(db, f"SELECT column_name, data_type FROM information_schema.columns WHERE table_schema='public' AND table_name='{tabla}' ORDER BY ordinal_position")
    return [tuple(f.split("\t")) for f in filas.splitlines() if f]


def columnas_mysql(db, tabla):
    filas = mysql(db, f"SELECT column_name FROM information_schema.columns WHERE table_schema='{db}' AND table_name='{tabla}' ORDER BY ordinal_position;")
    return [f for f in filas.splitlines()[1:] if f]


def seleccion(tabla_origen, destino_cols, alias, extra):
    """Expresiones SELECT en el orden de las columnas destino: misma columna del origen o una expresión propia."""
    origen = {c for c, _ in columnas_pg("monolito", tabla_origen)}
    exprs = []
    for c in destino_cols:
        if c in extra:
            exprs.append(extra[c])
        elif c in origen:
            exprs.append(f"{alias}.{c}")
        else:
            sys.exit(f"La columna {c} de {tabla_origen} no tiene origen")
    return exprs


def pg_a_pg(destino, tabla, desde=None, alias="t", extra=None, origen=None):
    origen = origen or tabla
    cols = [c for c, _ in columnas_pg(destino, tabla)]
    if not cols:
        sys.exit(f"La tabla {tabla} no existe en {destino}: arranca primero los microservicios")
    exprs = seleccion(origen, cols, alias, extra or {})
    consulta = f"SELECT {', '.join(exprs)} FROM {desde or f'{origen} {alias}'}"
    datos = ejecutar(["docker", "exec", "-i", "postgres", "psql", "-U", "postgres", "-d", "monolito", "-v", "ON_ERROR_STOP=1",
                      "-c", f"\\copy ({consulta}) TO STDOUT"], texto=False)
    ejecutar(["docker", "exec", "-i", "postgres", "psql", "-U", "postgres", "-d", destino, "-v", "ON_ERROR_STOP=1",
              "-c", "SET session_replication_role = replica",            # sin triggers: se copian los registros tal cual
              "-c", f"\\copy {tabla}({', '.join(cols)}) FROM STDIN"], entrada=datos, texto=False)
    if "id" in cols:
        psql(destino, f"SELECT setval(pg_get_serial_sequence('{tabla}', 'id'), coalesce((SELECT max(id) FROM {tabla}), 0) + 1, false)")
    print(f"  {destino}.{tabla}: {psql(destino, f'SELECT count(*) FROM {tabla}').strip()} filas")


def pg_a_mysql(destino, tabla, desde=None, alias="t", extra=None, origen=None):
    origen = origen or tabla
    cols = columnas_mysql(destino, tabla)
    if not cols:
        sys.exit(f"La tabla {tabla} no existe en {destino}: arranca primero los microservicios")
    tipos = dict(columnas_pg("monolito", origen))
    exprs = seleccion(origen, cols, alias, extra or {})
    partes = []
    for c, e in zip(cols, exprs):
        tipo = tipos.get(c, "")
        if tipo == "bytea" or c in ("imagen",):
            partes.append(f"CASE WHEN {e} IS NULL THEN 'NULL' ELSE 'X''' || encode({e}, 'hex') || '''' END")
        elif tipo == "boolean":
            partes.append(f"CASE WHEN {e} IS NULL THEN 'NULL' WHEN {e} THEN '1' ELSE '0' END")
        else:
            partes.append(f"quote_nullable(({e})::text)")
    consulta = (f"SELECT 'INSERT INTO {tabla} ({', '.join(cols)}) VALUES (' || concat_ws(', ', {', '.join(partes)}) || ');' "
                f"FROM {desde or f'{origen} {alias}'}")
    inserts = psql("monolito", consulta)
    mysql(destino, "SET NAMES utf8mb4; SET SESSION sql_mode = CONCAT(@@sql_mode, ',NO_BACKSLASH_ESCAPES'); SET FOREIGN_KEY_CHECKS = 0;\n" + inserts)
    print(f"  {destino}.{tabla}: {mysql(destino, f'SELECT count(*) FROM {tabla};').splitlines()[1]} filas")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    respaldo = pathlib.Path(sys.argv[1])

    # Solo sobre bases nuevas: no se pisan datos reales
    if int(psql("ms_cita", "SELECT count(*) FROM cita").strip() or 0) > 0 or \
            int(psql("ms_usuario", "SELECT count(*) FROM usuario WHERE rol <> 'ADMIN'").strip() or 0) > 0:
        sys.exit("Las bases de los microservicios ya tienen datos: la migración no se ejecuta.")

    print("1) Restaurando el respaldo en la base temporal 'monolito'...")
    psql("postgres", "DROP DATABASE IF EXISTS monolito", "CREATE DATABASE monolito")
    psql("postgres", "DO $$ BEGIN CREATE ROLE laboratorio; EXCEPTION WHEN duplicate_object THEN NULL; END $$")
    ejecutar(["docker", "exec", "-i", "postgres", "psql", "-U", "postgres", "-d", "monolito", "-q"],
             gzip.open(respaldo, "rb").read(), texto=False)

    print("2) Vaciando las bases nuevas (el administrador creado al arrancar se reemplaza por el del respaldo)...")
    psql("ms_usuario", "SET session_replication_role = replica", "TRUNCATE token_cuenta, usuario RESTART IDENTITY CASCADE")
    for db, tablas in (("ms_cita", "cita_evento, cita_analisis, cita"), ("ms_resultado", "resultado_item, resultado"),
                       ("ms_auditoria", "auditoria")):
        psql(db, "SET session_replication_role = replica", f"TRUNCATE {tablas} RESTART IDENTITY CASCADE")
    mysql("ms_analisis", "SET FOREIGN_KEY_CHECKS = 0; TRUNCATE analisis_parametro; TRUNCATE analisis;")
    mysql("ms_pago", "SET FOREIGN_KEY_CHECKS = 0; TRUNCATE comprobante; TRUNCATE pago; TRUNCATE configuracion;")

    print("3) Copiando datos:")
    pg_a_pg("ms_usuario", "usuario")
    pg_a_pg("ms_usuario", "token_cuenta")
    pg_a_mysql("ms_analisis", "analisis")
    pg_a_mysql("ms_analisis", "analisis_parametro")
    # Cita: se agrega la copia de los datos del paciente y del médico (antes eran FK a usuario)
    medico = "CASE WHEN m.id IS NULL THEN NULL ELSE (CASE WHEN m.sexo = 'F' THEN 'Dra. ' ELSE 'Dr. ' END) || m.nombres || ' ' || m.apellidos END"
    pg_a_pg("ms_cita", "cita", alias="c",
            desde="cita c JOIN usuario p ON p.id = c.paciente_id LEFT JOIN usuario m ON m.id = c.medico_id",
            extra={"paciente_nombres": "p.nombres", "paciente_apellidos": "p.apellidos", "paciente_dni": "p.dni",
                   "paciente_email": "p.email", "paciente_celular": "p.celular", "paciente_nacimiento": "p.fecha_nacimiento",
                   "paciente_sexo": "p.sexo", "medico_nombre": medico, "medico_email": "m.email", "medico_cmp": "m.cmp"})
    pg_a_pg("ms_cita", "cita_analisis")
    pg_a_pg("ms_cita", "cita_evento")
    pg_a_mysql("ms_pago", "pago")
    pg_a_mysql("ms_pago", "comprobante", origen="pago", alias="p", desde="pago p WHERE p.comprobante IS NOT NULL",
               extra={"pago_id": "p.id", "imagen": "p.comprobante"})
    pg_a_mysql("ms_pago", "configuracion")
    pg_a_pg("ms_resultado", "resultado", alias="r", desde="resultado r JOIN cita c ON c.id = r.cita_id",
            extra={"paciente_id": "c.paciente_id", "cita_fecha_hora": "c.fecha_hora"})
    pg_a_pg("ms_resultado", "resultado_item")
    pg_a_pg("ms_auditoria", "auditoria")

    psql("postgres", "DROP DATABASE monolito")
    print("Listo. Comprueba la cadena de auditoría en Administración → Auditoría → Verificar.")


if __name__ == "__main__":
    main()
