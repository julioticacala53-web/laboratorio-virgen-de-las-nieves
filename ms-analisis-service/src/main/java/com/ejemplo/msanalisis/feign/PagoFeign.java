package com.ejemplo.msanalisis.feign;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;

import java.util.Map;

/** Datos públicos de Yape (ms-pago-service), para responder en el chat. */
@FeignClient(name = "ms-pago-service", path = "/api/info", fallback = PagoFeignFallback.class)
public interface PagoFeign {

    @GetMapping
    Map<String, Object> info();
}
