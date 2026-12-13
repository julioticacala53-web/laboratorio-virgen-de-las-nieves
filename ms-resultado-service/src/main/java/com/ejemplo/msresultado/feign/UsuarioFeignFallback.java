package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.dto.UsuarioDto;
import org.springframework.stereotype.Component;

/** Si usuarios no responde, el informe usa un cargo genérico (el nombre ya viene en la sesión). */
@Component
public class UsuarioFeignFallback implements UsuarioFeign {

    @Override
    public UsuarioDto buscarPorId(Long id) {
        return new UsuarioDto(id, null, null, null, null);
    }
}
