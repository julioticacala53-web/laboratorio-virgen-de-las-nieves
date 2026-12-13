package com.ejemplo.msanalisis.feign;

import org.springframework.stereotype.Component;

import java.util.Map;

/** Si pagos no responde, el chat indica que se paga en la sede. */
@Component
public class PagoFeignFallback implements PagoFeign {

    @Override
    public Map<String, Object> info() {
        return Map.of();
    }
}
