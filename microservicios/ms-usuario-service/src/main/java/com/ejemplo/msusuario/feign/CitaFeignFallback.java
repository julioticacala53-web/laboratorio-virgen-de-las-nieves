package com.ejemplo.msusuario.feign;

import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

/** Si el servicio de citas no responde, se muestran los datos del paciente sin sus citas. */
@Component
public class CitaFeignFallback implements CitaFeign {

    /** Lista vacía única: permite saber que las citas no se pudieron consultar (y no que el paciente no tenga citas). */
    public static final List<Map<String, Object>> SIN_SERVICIO = java.util.Collections.unmodifiableList(new java.util.ArrayList<>());


    @Override
    public List<Map<String, Object>> delPaciente(Long pacienteId) {
        return SIN_SERVICIO;
    }

    @Override
    public Map<Long, Long> conteo(List<Long> pacienteIds) {
        return Map.of();
    }
}
