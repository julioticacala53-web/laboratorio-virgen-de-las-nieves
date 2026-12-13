package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.dto.AnalisisDto;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.List;

/** Parámetros de cada análisis (ms-analisis-service, 2 instancias con LoadBalancer). */
@FeignClient(name = "ms-analisis-service", path = "/api/analisis", fallback = AnalisisFeignFallback.class)
public interface AnalisisFeign {

    @GetMapping("/lote")
    List<AnalisisDto> buscarVarios(@RequestParam("ids") List<Long> ids);
}
