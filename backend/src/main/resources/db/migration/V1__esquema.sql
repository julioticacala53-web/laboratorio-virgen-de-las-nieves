-- Esquema del Portal Web del Laboratorio Clínico Virgen de las Nieves
-- Requisitos: RF-01 (identidad y auditoría), RF-04 (trazabilidad), RNF-03 (registros inalterables),
-- RNF-04 (conservación: no se borran usuarios, citas ni resultados).

-- ============ Identidad y acceso (RF-01, RF-07) ============
CREATE TABLE usuario (
    id                 BIGSERIAL PRIMARY KEY,
    email              VARCHAR(120) NOT NULL UNIQUE,          -- siempre en minúsculas; es el usuario de ingreso
    password           VARCHAR(100),                          -- BCrypt; NULL mientras la persona no crea su clave
    nombres            VARCHAR(80)  NOT NULL,
    apellidos          VARCHAR(80)  NOT NULL,
    dni                VARCHAR(8)   UNIQUE CHECK (dni ~ '^[0-9]{8}$'),
    celular            VARCHAR(9)   CHECK (celular ~ '^9[0-9]{8}$'),
    fecha_nacimiento   DATE,
    sexo               VARCHAR(1)     CHECK (sexo IN ('F','M')),
    rol                VARCHAR(20)  NOT NULL CHECK (rol IN ('PACIENTE','MEDICO','PERSONAL','ADMIN')),
    -- Médico: Colegio Médico del Perú, Registro Nacional de Especialista
    cmp                VARCHAR(6)   CHECK (cmp ~ '^[0-9]{4,6}$'),
    rne                VARCHAR(6)   CHECK (rne ~ '^[0-9]{3,6}$'),
    especialidad       VARCHAR(80),
    -- Personal: cargo y colegiatura (Colegio Tecnólogo Médico / Químico Farmacéutico / Biólogo)
    cargo              VARCHAR(80),
    colegiatura        VARCHAR(12),
    email_verificado   BOOLEAN      NOT NULL DEFAULT FALSE,
    activo             BOOLEAN      NOT NULL DEFAULT TRUE,
    intentos_fallidos  INT          NOT NULL DEFAULT 0,
    bloqueado_hasta    TIMESTAMP,
    version_sesion     INT          NOT NULL DEFAULT 0,       -- al cambiar la clave se invalidan las sesiones abiertas
    acepto_terminos_en TIMESTAMP,
    ultimo_acceso      TIMESTAMP,
    creado_en          TIMESTAMP    NOT NULL DEFAULT now(),
    CHECK (email = lower(email)),
    CHECK (rol <> 'MEDICO'   OR (cmp IS NOT NULL AND especialidad IS NOT NULL AND dni IS NOT NULL)),
    CHECK (rol <> 'PACIENTE' OR (dni IS NOT NULL AND fecha_nacimiento IS NOT NULL AND sexo IS NOT NULL))
);
CREATE UNIQUE INDEX ux_usuario_cmp ON usuario(cmp) WHERE cmp IS NOT NULL;
CREATE INDEX idx_usuario_rol ON usuario(rol);

-- Enlaces de un solo uso enviados por correo. Solo se guarda el SHA-256 del token, nunca el token.
CREATE TABLE token_cuenta (
    id          BIGSERIAL PRIMARY KEY,
    usuario_id  BIGINT      NOT NULL REFERENCES usuario(id),
    tipo        VARCHAR(20) NOT NULL CHECK (tipo IN ('VERIFICAR','RESTABLECER','INVITACION')),
    hash        VARCHAR(64)    NOT NULL UNIQUE,
    expira_en   TIMESTAMP   NOT NULL,
    usado_en    TIMESTAMP,
    creado_en   TIMESTAMP   NOT NULL DEFAULT now()
);
CREATE INDEX idx_token_usuario ON token_cuenta(usuario_id, tipo);

-- ============ Catálogo (RF-02) ============
CREATE TABLE analisis (
    id             BIGSERIAL PRIMARY KEY,
    codigo         VARCHAR(20)   NOT NULL UNIQUE,
    nombre         VARCHAR(120)  NOT NULL,
    categoria      VARCHAR(60)   NOT NULL,
    precio         NUMERIC(10,2) NOT NULL CHECK (precio >= 0),
    entrega        VARCHAR(40)   NOT NULL,
    preparacion    VARCHAR(160)  NOT NULL,
    ayuno_horas    INT           NOT NULL DEFAULT 0 CHECK (ayuno_horas BETWEEN 0 AND 14),
    requiere_orden BOOLEAN       NOT NULL DEFAULT FALSE,
    activo         BOOLEAN       NOT NULL DEFAULT TRUE
);

-- Parámetros que mide cada análisis, con su unidad y rango de referencia (plantilla de resultados)
CREATE TABLE analisis_parametro (
    id          BIGSERIAL PRIMARY KEY,
    analisis_id BIGINT        NOT NULL REFERENCES analisis(id),
    orden       INT           NOT NULL,
    nombre      VARCHAR(100)  NOT NULL,
    unidad      VARCHAR(30)   NOT NULL,
    ref_min     NUMERIC(12,3),
    ref_max     NUMERIC(12,3),
    UNIQUE (analisis_id, orden)
);

-- ============ Citas y trazabilidad de la muestra (RF-03, RF-04) ============
CREATE TABLE cita (
    id                 BIGSERIAL PRIMARY KEY,
    codigo             VARCHAR(20)   NOT NULL UNIQUE,       -- orden: VN-AAMM-####
    codigo_muestra     VARCHAR(20)   UNIQUE,                -- se asigna al recibir la muestra: M-AAMMDD-XXXX
    paciente_id        BIGINT        NOT NULL REFERENCES usuario(id),
    medico_id          BIGINT        REFERENCES usuario(id), -- asignado explícitamente por el laboratorio (RF-06)
    medico_solicitante VARCHAR(120),                         -- lo indica el paciente al reservar (opcional)
    fecha_hora         TIMESTAMP     NOT NULL,
    modalidad          VARCHAR(20)   NOT NULL CHECK (modalidad IN ('SEDE','DOMICILIO')),
    direccion          VARCHAR(200),
    tiene_orden        BOOLEAN       NOT NULL DEFAULT FALSE,
    estado             VARCHAR(20)   NOT NULL CHECK (estado IN ('PENDIENTE','RECIBIDA','EN_ANALISIS','EN_VALIDACION','PUBLICADA','CANCELADA')),
    total              NUMERIC(10,2) NOT NULL CHECK (total >= 0),
    creada_en          TIMESTAMP     NOT NULL DEFAULT now(),
    CHECK (modalidad <> 'DOMICILIO' OR direccion IS NOT NULL)
);
CREATE INDEX idx_cita_paciente ON cita(paciente_id);
CREATE INDEX idx_cita_medico ON cita(medico_id);
CREATE INDEX idx_cita_fecha ON cita(fecha_hora);
CREATE INDEX idx_cita_estado ON cita(estado);

CREATE TABLE cita_analisis (
    cita_id     BIGINT NOT NULL REFERENCES cita(id),
    analisis_id BIGINT NOT NULL REFERENCES analisis(id),
    PRIMARY KEY (cita_id, analisis_id)
);

-- Historial de estados: quién y cuándo (RF-04.9). Solo se agregan filas.
CREATE TABLE cita_evento (
    id             BIGSERIAL PRIMARY KEY,
    cita_id        BIGINT       NOT NULL REFERENCES cita(id),
    estado         VARCHAR(20)  NOT NULL,
    usuario_id     BIGINT       REFERENCES usuario(id),
    usuario_nombre VARCHAR(170) NOT NULL,
    nota           VARCHAR(300),
    fecha          TIMESTAMP    NOT NULL DEFAULT now()
);
CREATE INDEX idx_evento_cita ON cita_evento(cita_id);

-- ============ Resultados (RF-05) ============
CREATE TABLE resultado (
    id                  BIGSERIAL PRIMARY KEY,
    cita_id             BIGINT       NOT NULL UNIQUE REFERENCES cita(id),
    registrado_por_id   BIGINT       NOT NULL REFERENCES usuario(id),
    registrado_por      VARCHAR(170) NOT NULL,
    registrado_en       TIMESTAMP    NOT NULL,
    validado_por_id     BIGINT       REFERENCES usuario(id),
    validado_por        VARCHAR(170),
    validado_cargo      VARCHAR(120),
    validado_en         TIMESTAMP,
    codigo_verificacion VARCHAR(16)  UNIQUE,                -- impreso en el PDF para comprobar autenticidad
    observacion         VARCHAR(500)
);

CREATE TABLE resultado_item (
    id           BIGSERIAL PRIMARY KEY,
    resultado_id BIGINT         NOT NULL REFERENCES resultado(id) ON DELETE CASCADE,
    orden        INT            NOT NULL,
    prueba       VARCHAR(100)   NOT NULL,
    valor        NUMERIC(12,3)  NOT NULL,
    unidad       VARCHAR(30)    NOT NULL,
    ref_min      NUMERIC(12,3),
    ref_max      NUMERIC(12,3)
);
CREATE INDEX idx_item_resultado ON resultado_item(resultado_id);

-- ============ Pagos (Yape o en sede) ============
CREATE TABLE pago (
    id               BIGSERIAL PRIMARY KEY,
    cita_id          BIGINT        NOT NULL UNIQUE REFERENCES cita(id),
    metodo           VARCHAR(10)   NOT NULL CHECK (metodo IN ('YAPE','SEDE')),
    monto            NUMERIC(10,2) NOT NULL CHECK (monto >= 0),
    estado           VARCHAR(15)   NOT NULL CHECK (estado IN ('PENDIENTE','POR_CONFIRMAR','CONFIRMADO','RECHAZADO')),
    operacion        VARCHAR(20)   UNIQUE,                  -- número de operación de Yape (no se puede repetir)
    celular_pagador  VARCHAR(9),
    comprobante      BYTEA,                                 -- captura opcional (PNG/JPG, máx. 2 MB)
    comprobante_tipo VARCHAR(20),
    reportado_en     TIMESTAMP,
    revisado_por     VARCHAR(170),
    revisado_en      TIMESTAMP,
    motivo_rechazo   VARCHAR(200)
);
CREATE INDEX idx_pago_estado ON pago(estado);

-- Configuración editable por el administrador (número y QR de Yape, etc.)
CREATE TABLE configuracion (
    clave   VARCHAR(40) PRIMARY KEY,
    texto   VARCHAR(500),
    binario BYTEA
);

-- ============ Auditoría (RF-01.3, RNF-03) ============
-- Cada fila guarda el hash de la anterior (cadena de hashes): si alguien altera o borra
-- una fila directamente en la base, la verificación lo detecta.
CREATE TABLE auditoria (
    id             BIGSERIAL PRIMARY KEY,
    fecha          TIMESTAMP    NOT NULL DEFAULT date_trunc('milliseconds', now()),
    usuario_id     BIGINT,
    usuario_email  VARCHAR(120),
    accion         VARCHAR(40)  NOT NULL,
    detalle        VARCHAR(500),
    ip             VARCHAR(45),
    hash_anterior  VARCHAR(64),
    hash           VARCHAR(64)     NOT NULL
);
CREATE INDEX idx_auditoria_fecha ON auditoria(fecha DESC);
CREATE INDEX idx_auditoria_usuario ON auditoria(usuario_id);

CREATE FUNCTION auditoria_hash(prev TEXT, f TIMESTAMP, uid BIGINT, mail TEXT, acc TEXT, det TEXT, ip TEXT)
RETURNS VARCHAR(64) LANGUAGE sql IMMUTABLE AS $$
    SELECT encode(sha256(convert_to(concat_ws('|', coalesce(prev, ''), to_char(f, 'YYYY-MM-DD"T"HH24:MI:SS.MS'),
           coalesce(uid::text, ''), coalesce(mail, ''), acc, coalesce(det, ''), coalesce(ip, '')), 'UTF8')), 'hex')
$$;

CREATE FUNCTION auditoria_encadenar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(424242);              -- una inserción a la vez para no romper la cadena
    SELECT hash INTO NEW.hash_anterior FROM auditoria ORDER BY id DESC LIMIT 1;
    NEW.hash := auditoria_hash(NEW.hash_anterior, NEW.fecha, NEW.usuario_id, NEW.usuario_email, NEW.accion, NEW.detalle, NEW.ip);
    RETURN NEW;
END $$;
CREATE TRIGGER trg_auditoria_hash BEFORE INSERT ON auditoria FOR EACH ROW EXECUTE FUNCTION auditoria_encadenar();

-- Registros permanentes: no se pueden modificar ni borrar
CREATE FUNCTION solo_insertar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'La tabla % es de solo inserción (registro permanente)', TG_TABLE_NAME;
END $$;
CREATE TRIGGER trg_auditoria_inmutable BEFORE UPDATE OR DELETE ON auditoria FOR EACH ROW EXECUTE FUNCTION solo_insertar();
CREATE TRIGGER trg_evento_inmutable BEFORE UPDATE OR DELETE ON cita_evento FOR EACH ROW EXECUTE FUNCTION solo_insertar();

-- Conservación (RNF-04): usuarios, citas y resultados no se borran (se desactivan)
CREATE FUNCTION no_borrar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'No se permite borrar registros de % (NTS 139-MINSA)', TG_TABLE_NAME;
END $$;
CREATE TRIGGER trg_usuario_no_borrar BEFORE DELETE ON usuario FOR EACH ROW EXECUTE FUNCTION no_borrar();
CREATE TRIGGER trg_cita_no_borrar BEFORE DELETE ON cita FOR EACH ROW EXECUTE FUNCTION no_borrar();
CREATE TRIGGER trg_pago_no_borrar BEFORE DELETE ON pago FOR EACH ROW EXECUTE FUNCTION no_borrar();
CREATE TRIGGER trg_resultado_no_borrar BEFORE DELETE ON resultado FOR EACH ROW EXECUTE FUNCTION no_borrar();

-- Un resultado validado ya no cambia
CREATE FUNCTION resultado_congelado() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.validado_en IS NOT NULL THEN
        RAISE EXCEPTION 'El resultado ya fue validado y publicado; no se puede modificar';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER trg_resultado_congelado BEFORE UPDATE ON resultado FOR EACH ROW EXECUTE FUNCTION resultado_congelado();

CREATE FUNCTION item_congelado() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM resultado WHERE id = coalesce(OLD.resultado_id, NEW.resultado_id) AND validado_en IS NOT NULL) THEN
        RAISE EXCEPTION 'El resultado ya fue validado y publicado; no se puede modificar';
    END IF;
    RETURN coalesce(NEW, OLD);
END $$;
CREATE TRIGGER trg_item_congelado BEFORE INSERT OR UPDATE OR DELETE ON resultado_item FOR EACH ROW EXECUTE FUNCTION item_congelado();
