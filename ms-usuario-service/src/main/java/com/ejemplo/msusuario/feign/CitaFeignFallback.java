package com.ejemplo.msusuario.feign;

import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

/** Si el servicio de citas no responde, se muestran los datos del paciente sin sus citas. */
@Component
public class CitaFeignFallback implements CitaFeign {

    @Override
    public List<Map<String, Object>> delPaciente(Long pacienteId) {
        return List.of();
    }

    @Override
    public Map<Long, Long> conteo(List<Long> pacienteIds) {
        return Map.of();
    }
}
