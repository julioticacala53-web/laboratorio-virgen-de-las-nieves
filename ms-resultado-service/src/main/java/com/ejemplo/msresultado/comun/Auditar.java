package com.ejemplo.msresultado.comun;

import com.ejemplo.msresultado.dto.RegistroAuditoria;
import com.ejemplo.msresultado.feign.AuditoriaFeign;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

/** Registro de auditoría (RF-01.3 / RNF-03): se envía por Feign a ms-auditoria-service. */
@Service
@RequiredArgsConstructor
public class Auditar {

    private final AuditoriaFeign auditoria;

    public void registrar(SesionUsuario quien, String accion, String detalle) {
        registrar(quien == null ? null : quien.id(), quien == null ? null : quien.email(), accion, detalle);
    }

    public void registrar(Long usuarioId, String email, String accion, String detalle) {
        String d = detalle == null ? null : detalle.length() > 500 ? detalle.substring(0, 500) : detalle;
        auditoria.registrar(new RegistroAuditoria(usuarioId, email, accion, d, ipActual()));
    }

    public static String ipActual() {
        if (RequestContextHolder.getRequestAttributes() instanceof ServletRequestAttributes a) {
            HttpServletRequest r = a.getRequest();
            return r.getRemoteAddr();
        }
        return null;
    }
}
