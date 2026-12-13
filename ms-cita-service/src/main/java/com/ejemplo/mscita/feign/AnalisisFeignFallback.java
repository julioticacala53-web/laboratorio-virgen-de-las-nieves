package com.ejemplo.mscita.feign;

import com.ejemplo.mscita.dto.AnalisisDto;
import org.springframework.stereotype.Component;

import java.util.List;

/** Circuit Breaker: si el catálogo cae, cada análisis se muestra como "Servicio no disponible" (respuesta 200). */
@Component
public class AnalisisFeignFallback implements AnalisisFeign {

    @Override
    public List<AnalisisDto> buscarVarios(List<Long> ids) {
        return ids.stream().map(AnalisisDto::noDisponible).toList();
    }

    @Override
    public List<AnalisisDto> listar() {
        return List.of();
    }
}
