package com.ejemplo.mscita.feign;

import com.ejemplo.mscita.dto.UsuarioDto;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

/** Datos del paciente o del médico (ms-usuario-service). */
@FeignClient(name = "ms-usuario-service", path = "/interno/usuarios", fallbackFactory = UsuarioFeignFallback.class)
public interface UsuarioFeign {

    @GetMapping("/{id}")
    UsuarioDto buscarPorId(@PathVariable("id") Long id);
}
