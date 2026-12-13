-- Se ejecuta al arrancar, después de que Hibernate crea las tablas (spring.sql.init, separador @@).
-- Historial de la cita: solo inserción. Citas: no se borran (NTS 139-MINSA, se cancelan).
CREATE OR REPLACE FUNCTION solo_insertar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'La tabla % es de solo inserción (registro permanente)', TG_TABLE_NAME;
END $$
@@
CREATE OR REPLACE TRIGGER trg_evento_inmutable BEFORE UPDATE OR DELETE ON cita_evento FOR EACH ROW EXECUTE FUNCTION solo_insertar()
@@
CREATE OR REPLACE FUNCTION no_borrar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'No se permite borrar registros de % (NTS 139-MINSA)', TG_TABLE_NAME;
END $$
@@
CREATE OR REPLACE TRIGGER trg_cita_no_borrar BEFORE DELETE ON cita FOR EACH ROW EXECUTE FUNCTION no_borrar()
