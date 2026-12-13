-- Se ejecuta al arrancar, después de que Hibernate crea las tablas (spring.sql.init, separador @@).
-- Cadena de hashes: si alguien altera o borra una fila directamente en la base, la verificación lo detecta.
ALTER TABLE auditoria ALTER COLUMN fecha SET DEFAULT date_trunc('milliseconds', now())
@@
CREATE OR REPLACE FUNCTION auditoria_hash(prev TEXT, f TIMESTAMP, uid BIGINT, mail TEXT, acc TEXT, det TEXT, ip TEXT)
RETURNS VARCHAR(64) LANGUAGE sql IMMUTABLE AS $$
    SELECT encode(sha256(convert_to(concat_ws('|', coalesce(prev, ''), to_char(f, 'YYYY-MM-DD"T"HH24:MI:SS.MS'),
           coalesce(uid::text, ''), coalesce(mail, ''), acc, coalesce(det, ''), coalesce(ip, '')), 'UTF8')), 'hex')
$$
@@
CREATE OR REPLACE FUNCTION auditoria_encadenar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(424242);              -- una inserción a la vez para no romper la cadena
    SELECT hash INTO NEW.hash_anterior FROM auditoria ORDER BY id DESC LIMIT 1;
    NEW.hash := auditoria_hash(NEW.hash_anterior, NEW.fecha, NEW.usuario_id, NEW.usuario_email, NEW.accion, NEW.detalle, NEW.ip);
    RETURN NEW;
END $$
@@
CREATE OR REPLACE TRIGGER trg_auditoria_hash BEFORE INSERT ON auditoria FOR EACH ROW EXECUTE FUNCTION auditoria_encadenar()
@@
-- Registro permanente: no se puede modificar ni borrar
CREATE OR REPLACE FUNCTION solo_insertar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'La tabla % es de solo inserción (registro permanente)', TG_TABLE_NAME;
END $$
@@
CREATE OR REPLACE TRIGGER trg_auditoria_inmutable BEFORE UPDATE OR DELETE ON auditoria FOR EACH ROW EXECUTE FUNCTION solo_insertar()
