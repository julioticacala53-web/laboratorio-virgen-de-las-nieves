package com.ejemplo.msauditoria.service.impl;

import com.ejemplo.msauditoria.dto.Actividad;
import com.ejemplo.msauditoria.dto.Pagina;
import com.ejemplo.msauditoria.dto.RegistroAuditoria;
import com.ejemplo.msauditoria.entity.Auditoria;
import com.ejemplo.msauditoria.repository.AuditoriaRepository;
import com.ejemplo.msauditoria.service.AuditoriaService;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class AuditoriaServiceImpl implements AuditoriaService {

    private final AuditoriaRepository auditoriaRepository;
    private final JdbcTemplate jdbc;

    /** Se inserta con SQL: la base pone la fecha y calcula el hash encadenado con la fila anterior. */
    @Override
    @Transactional
    public void registrar(RegistroAuditoria r) {
        String d = r.detalle() == null ? null : r.detalle().length() > 500 ? r.detalle().substring(0, 500) : r.detalle();
        jdbc.update("INSERT INTO auditoria (usuario_id, usuario_email, accion, detalle, ip) VALUES (?, ?, ?, ?, ?)",
                r.usuarioId(), r.usuarioEmail(), r.accion(), d, r.ip());
    }

    @Override
    @Transactional(readOnly = true)
    public Pagina<Auditoria> buscar(String accion, String q, int pagina) {
        return Pagina.of(auditoriaRepository.buscar(accion.trim(), q.trim().toLowerCase(), PageRequest.of(Math.max(0, pagina), 30)));
    }

    /** Recalcula toda la cadena de hashes. Devuelve el primer id alterado o vacío si está íntegra. */
    @Override
    @Transactional(readOnly = true)
    public Map<String, Object> verificar() {
        Long total = jdbc.queryForObject("SELECT count(*) FROM auditoria", Long.class);
        var rotos = jdbc.queryForList("""
                SELECT id FROM (
                  SELECT id, hash, hash_anterior, lag(hash) OVER (ORDER BY id) AS previo,
                         auditoria_hash(lag(hash) OVER (ORDER BY id), fecha, usuario_id, usuario_email, accion, detalle, ip) AS calculado
                  FROM auditoria) t
                WHERE hash <> calculado OR coalesce(hash_anterior, '') <> coalesce(previo, '')
                ORDER BY id LIMIT 1""", Long.class);
        return Map.of("registros", total, "integra", rotos.isEmpty(), "primerAlterado", rotos.isEmpty() ? "" : rotos.get(0));
    }

    /** Últimas 15 acciones de la cuenta (las suyas o los intentos con su correo). */
    @Override
    @Transactional(readOnly = true)
    public List<Actividad> actividad(Long usuarioId, String email) {
        return auditoriaRepository.buscar("", email.toLowerCase(), PageRequest.of(0, 40)).stream()
                .filter(a -> usuarioId.equals(a.getUsuarioId()) || (a.getUsuarioId() == null && email.equals(a.getUsuarioEmail())))
                .limit(15).map(a -> new Actividad(a.getAccion(), a.getDetalle(), a.getIp(), a.getFecha())).toList();
    }
}
