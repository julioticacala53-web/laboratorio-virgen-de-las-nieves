package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.dto.AnalisisDto;
import org.springframework.stereotype.Component;

import java.util.List;

/** Si el catálogo cae, la plantilla sale sin parámetros sugeridos: el personal puede escribirlos a mano. */
@Component
public class AnalisisFeignFallback implements AnalisisFeign {

    @Override
    public List<AnalisisDto> buscarVarios(List<Long> ids) {
        return ids.stream().map(id -> new AnalisisDto(id, "Servicio no disponible", null, List.of())).toList();
    }
}
