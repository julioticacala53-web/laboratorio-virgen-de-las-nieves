package com.ejemplo.msauditoria.config;

import com.ejemplo.msauditoria.feign.SesionFeign;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * El JWT dura horas, pero una cuenta desactivada o un "cerrar todas las sesiones" debe cortar el acceso ya.
 * Se compara la versión de sesión del token (claim "v") con la de ms-usuario-service, guardando la respuesta
 * 15 segundos para no consultar en cada petición. Si ms-usuario-service no responde, se confía en el token
 * (un servicio caído no debe dejar a todos fuera); la próxima consulta vuelve a revisar.
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class SesionVigente {

    private static final long CACHE_MS = 15_000;
    private record Estado(boolean activo, long version, long hasta) {}

    private final SesionFeign feign;
    private final Map<Long, Estado> cache = new ConcurrentHashMap<>();

    public boolean vigente(Long usuarioId, Number versionToken) {
        if (versionToken == null) return false;
        long ahora = System.currentTimeMillis();
        Estado e = cache.get(usuarioId);
        if (e == null || e.hasta() < ahora) {
            try {
                Map<String, Object> r = feign.sesion(usuarioId);
                e = new Estado(Boolean.TRUE.equals(r.get("activo")), ((Number) r.get("version")).longValue(), ahora + CACHE_MS);
                cache.put(usuarioId, e);
            } catch (Exception ex) {
                log.warn("No se pudo revisar la sesión del usuario {}: {}", usuarioId, ex.getMessage());
                return true;
            }
        }
        return e.activo() && e.version() == versionToken.longValue();
    }
}
