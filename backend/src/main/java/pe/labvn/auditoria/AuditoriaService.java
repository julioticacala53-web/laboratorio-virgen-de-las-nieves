package pe.labvn.auditoria;

import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;
import pe.labvn.usuario.Usuario;

import java.util.Map;

/**
 * Registro de auditoría (RF-01.3 / RNF-03). Se guarda en una transacción propia para que
 * quede constancia incluso si la operación principal falla (p. ej. un intento de ingreso fallido).
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class AuditoriaService {

    private final JdbcTemplate jdbc;

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void registrar(Usuario quien, String accion, String detalle) {
        registrar(quien == null ? null : quien.getId(), quien == null ? null : quien.getEmail(), accion, detalle);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void registrar(Long usuarioId, String email, String accion, String detalle) {
        String d = detalle == null ? null : detalle.length() > 500 ? detalle.substring(0, 500) : detalle;
        jdbc.update("INSERT INTO auditoria (usuario_id, usuario_email, accion, detalle, ip) VALUES (?, ?, ?, ?, ?)",
                usuarioId, email, accion, d, ipActual());
    }

    /** Recalcula toda la cadena de hashes. Devuelve el primer id alterado o null si está íntegra. */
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

    public static String ipActual() {
        if (RequestContextHolder.getRequestAttributes() instanceof ServletRequestAttributes a) {
            HttpServletRequest r = a.getRequest();
            return r.getRemoteAddr();
        }
        return null;
    }
}
