-- Se ejecuta al arrancar, después de que Hibernate crea las tablas (spring.sql.init, separador @@).
-- Usuarios: no se borran (NTS 139-MINSA); se desactivan.
CREATE OR REPLACE FUNCTION no_borrar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'No se permite borrar registros de % (NTS 139-MINSA)', TG_TABLE_NAME;
END $$
@@
CREATE OR REPLACE TRIGGER trg_usuario_no_borrar BEFORE DELETE ON usuario FOR EACH ROW EXECUTE FUNCTION no_borrar()
