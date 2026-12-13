package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.dto.RegistroAuditoria;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;

/** Bitácora inmutable del laboratorio (ms-auditoria-service). */
@FeignClient(name = "ms-auditoria-service", path = "/interno/auditoria", fallback = AuditoriaFeignFallback.class)
public interface AuditoriaFeign {

    @PostMapping
    void registrar(@RequestBody RegistroAuditoria registro);
}
