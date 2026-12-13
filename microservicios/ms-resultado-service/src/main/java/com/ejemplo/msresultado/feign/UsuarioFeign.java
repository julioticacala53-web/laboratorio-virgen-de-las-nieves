package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.dto.UsuarioDto;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

/** Datos de quien valida (ms-usuario-service). */
@FeignClient(name = "ms-usuario-service", path = "/interno/usuarios", fallback = UsuarioFeignFallback.class)
public interface UsuarioFeign {

    @GetMapping("/{id}")
    UsuarioDto buscarPorId(@PathVariable("id") Long id);
}
