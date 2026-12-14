package com.ejemplo.msresultado.feign;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

import java.util.Map;

/** Estado de la sesión de un usuario en ms-usuario-service (activo y versión de sesión). */
@FeignClient(name = "ms-usuario-service", contextId = "sesionFeign")
public interface SesionFeign {

    @GetMapping("/interno/usuarios/{id}/sesion")
    Map<String, Object> sesion(@PathVariable("id") Long id);
}
