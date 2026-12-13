package com.ejemplo.msusuario.feign;

import com.ejemplo.msusuario.dto.Actividad;
import com.ejemplo.msusuario.dto.RegistroAuditoria;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.List;

/** Bitácora inmutable del laboratorio (ms-auditoria-service). */
@FeignClient(name = "ms-auditoria-service", path = "/interno/auditoria", fallback = AuditoriaFeignFallback.class)
public interface AuditoriaFeign {

    @PostMapping
    void registrar(@RequestBody RegistroAuditoria registro);

    @GetMapping("/actividad")
    List<Actividad> actividad(@RequestParam("usuarioId") Long usuarioId, @RequestParam("email") String email);
}
