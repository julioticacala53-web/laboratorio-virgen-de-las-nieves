-- Solo en la copia de demostración: fechas coherentes para el manual
ALTER TABLE cita_evento DISABLE TRIGGER trg_evento_inmutable;
UPDATE cita SET fecha_hora='2026-12-10 07:00', creada_en='2026-12-08 19:12', codigo_muestra='M-261210-PAUQ' WHERE id=1;
UPDATE cita SET fecha_hora='2026-12-11 07:30', creada_en='2026-12-09 20:03', codigo_muestra='M-261211-W9UV' WHERE id=2;
UPDATE cita SET fecha_hora='2026-12-14 07:00', creada_en='2026-12-12 18:41' WHERE id=3;
UPDATE cita SET fecha_hora='2026-12-14 07:30', creada_en='2026-12-12 21:15' WHERE id=4;
UPDATE cita SET fecha_hora='2026-12-14 08:00', creada_en='2026-12-13 09:02' WHERE id=5;
WITH e AS (SELECT ev.id, ev.cita_id, row_number() OVER (PARTITION BY ev.cita_id ORDER BY ev.id) n FROM cita_evento ev WHERE ev.cita_id<=5)
UPDATE cita_evento x SET fecha = CASE WHEN e.n=1 THEN c.creada_en
  WHEN c.id<=2 THEN c.fecha_hora + (e.n-2) * interval '95 minutes' + interval '4 minutes'
  ELSE c.fecha_hora + (e.n-2) * interval '12 minutes' + interval '3 minutes' END
FROM e JOIN cita c ON c.id=e.cita_id WHERE x.id=e.id;
ALTER TABLE cita_evento ENABLE TRIGGER trg_evento_inmutable;
