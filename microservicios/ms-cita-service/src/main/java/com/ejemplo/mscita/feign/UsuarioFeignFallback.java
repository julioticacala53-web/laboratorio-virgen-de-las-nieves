package com.ejemplo.mscita.feign;

import com.ejemplo.mscita.comun.Fallos;
import com.ejemplo.mscita.dto.UsuarioDto;
import org.springframework.cloud.openfeign.FallbackFactory;
import org.springframework.stereotype.Component;

/** Sin los datos del usuario no se puede reservar ni asignar: se avisa con 503 (o se reenvía el 404). */
@Component
public class UsuarioFeignFallback implements FallbackFactory<UsuarioFeign> {

    @Override
    public UsuarioFeign create(Throwable causa) {
        return id -> {
            throw Fallos.traducir(causa, "El servicio de usuarios");
        };
    }
}
