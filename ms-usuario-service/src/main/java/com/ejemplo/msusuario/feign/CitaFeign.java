package com.ejemplo.msusuario.feign;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;

import java.util.List;
import java.util.Map;

/** Citas de los pacientes (ms-cita-service). Se reciben tal cual para reenviarlas al navegador. */
@FeignClient(name = "ms-cita-service", path = "/interno/citas", fallback = CitaFeignFallback.class)
public interface CitaFeign {

    @GetMapping("/paciente/{pacienteId}")
    List<Map<String, Object>> delPaciente(@PathVariable("pacienteId") Long pacienteId);

    /** Cuántas citas tiene cada paciente (para la lista de pacientes del personal). */
    @PostMapping("/conteo-pacientes")
    Map<Long, Long> conteo(@RequestBody List<Long> pacienteIds);
}
