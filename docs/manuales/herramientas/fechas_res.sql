ALTER TABLE resultado DISABLE TRIGGER trg_resultado_congelado;
UPDATE resultado SET cita_fecha_hora='2026-12-10 07:00', registrado_en='2026-12-10 11:20', validado_en='2026-12-10 15:40' WHERE cita_id=1;
UPDATE resultado SET cita_fecha_hora='2026-12-11 07:30', registrado_en='2026-12-11 10:50', validado_en='2026-12-11 16:05' WHERE cita_id=2;
UPDATE resultado SET cita_fecha_hora='2026-12-14 07:00', registrado_en='2026-12-14 08:25' WHERE cita_id=3;
ALTER TABLE resultado ENABLE TRIGGER trg_resultado_congelado;
