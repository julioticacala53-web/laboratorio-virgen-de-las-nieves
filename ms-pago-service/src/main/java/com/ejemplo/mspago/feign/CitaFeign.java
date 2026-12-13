package com.ejemplo.mspago.feign;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/** Citas (ms-cita-service). Se reciben como Map para reenviarlas al navegador con la misma forma JSON. */
@FeignClient(name = "ms-cita-service", path = "/interno/citas", fallbackFactory = CitaFeignFallback.class)
public interface CitaFeign {

    @GetMapping("/{id}")
    Map<String, Object> buscar(@PathVariable("id") Long id);

    @PostMapping("/lote")
    List<Map<String, Object>> buscarVarias(@RequestBody List<Long> ids);
}
