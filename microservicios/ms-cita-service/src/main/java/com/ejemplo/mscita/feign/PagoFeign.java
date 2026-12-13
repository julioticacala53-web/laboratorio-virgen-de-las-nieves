package com.ejemplo.mscita.feign;

import com.ejemplo.mscita.dto.CitaDtos.CobroSede;
import com.ejemplo.mscita.dto.CitaDtos.PagoNuevo;
import com.ejemplo.mscita.dto.PagoDto;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/** Pagos de las citas (ms-pago-service). */
@FeignClient(name = "ms-pago-service", path = "/interno/pagos", fallbackFactory = PagoFeignFallback.class)
public interface PagoFeign {

    @PostMapping
    PagoDto crear(@RequestBody PagoNuevo pago);

    @PostMapping("/lote")
    List<PagoDto> deCitas(@RequestBody List<Long> citaIds);

    @PostMapping("/cita/{citaId}/cobro-sede")
    PagoDto cobrarEnSede(@PathVariable("citaId") Long citaId, @RequestBody CobroSede cobro);

    @GetMapping("/por-confirmar/conteo")
    long porConfirmar();

}
