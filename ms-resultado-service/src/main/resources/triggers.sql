-- Se ejecuta al arrancar, después de que Hibernate crea las tablas (spring.sql.init, separador @@).
-- Resultados: no se borran (NTS 139-MINSA) y, una vez validados, ya no cambian.
CREATE OR REPLACE FUNCTION no_borrar() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'No se permite borrar registros de % (NTS 139-MINSA)', TG_TABLE_NAME;
END $$
@@
CREATE OR REPLACE TRIGGER trg_resultado_no_borrar BEFORE DELETE ON resultado FOR EACH ROW EXECUTE FUNCTION no_borrar()
@@
CREATE OR REPLACE FUNCTION resultado_congelado() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.validado_en IS NOT NULL THEN
        RAISE EXCEPTION 'El resultado ya fue validado y publicado; no se puede modificar';
    END IF;
    RETURN NEW;
END $$
@@
CREATE OR REPLACE TRIGGER trg_resultado_congelado BEFORE UPDATE ON resultado FOR EACH ROW EXECUTE FUNCTION resultado_congelado()
@@
CREATE OR REPLACE FUNCTION item_congelado() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM resultado WHERE id = coalesce(OLD.resultado_id, NEW.resultado_id) AND validado_en IS NOT NULL) THEN
        RAISE EXCEPTION 'El resultado ya fue validado y publicado; no se puede modificar';
    END IF;
    RETURN coalesce(NEW, OLD);
END $$
@@
CREATE OR REPLACE TRIGGER trg_item_congelado BEFORE INSERT OR UPDATE OR DELETE ON resultado_item FOR EACH ROW EXECUTE FUNCTION item_congelado()
