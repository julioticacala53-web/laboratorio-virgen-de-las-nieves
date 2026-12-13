package com.ejemplo.mscita.feign;

import com.ejemplo.mscita.dto.AnalisisDto;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.List;

/**
 * Catálogo de análisis (ms-analisis-service, 2 instancias). El nombre es el registrado en Eureka:
 * Feign usa el LoadBalancer y reparte las llamadas entre las dos instancias (round robin).
 */
@FeignClient(name = "ms-analisis-service", path = "/api/analisis", fallback = AnalisisFeignFallback.class)
public interface AnalisisFeign {

    @GetMapping("/lote")
    List<AnalisisDto> buscarVarios(@RequestParam("ids") List<Long> ids);

    @GetMapping
    List<AnalisisDto> listar();
}
