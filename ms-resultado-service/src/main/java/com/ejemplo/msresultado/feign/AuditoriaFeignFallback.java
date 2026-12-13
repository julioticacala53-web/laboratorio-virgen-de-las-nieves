package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.dto.RegistroAuditoria;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

/** Si la auditoría no responde, la operación del usuario no se detiene: la acción queda en el log del servicio. */
@Slf4j
@Component
public class AuditoriaFeignFallback implements AuditoriaFeign {

    @Override
    public void registrar(RegistroAuditoria r) {
        log.warn("Auditoría no disponible. Pendiente: {} · usuario {} · {}", r.accion(), r.usuarioId(), r.detalle());
    }
}
