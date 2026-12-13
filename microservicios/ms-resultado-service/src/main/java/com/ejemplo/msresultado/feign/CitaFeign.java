package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.dto.CitaDto;
import com.ejemplo.msresultado.dto.EventoCita;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Citas (ms-cita-service). */
@FeignClient(name = "ms-cita-service", path = "/interno/citas", fallbackFactory = CitaFeignFallback.class)
public interface CitaFeign {

    @GetMapping("/{id}")
    CitaDto buscar(@PathVariable("id") Long id);

    @GetMapping("/medico/{medicoId}")
    List<CitaDto> casosDelMedico(@PathVariable("medicoId") Long medicoId, @RequestParam("q") String q);

    @PostMapping("/{id}/eventos")
    CitaDto registrarEvento(@PathVariable("id") Long id, @RequestBody EventoCita evento);
}
