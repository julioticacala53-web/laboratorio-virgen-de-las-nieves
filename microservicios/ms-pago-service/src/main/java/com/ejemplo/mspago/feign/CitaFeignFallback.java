package com.ejemplo.mspago.feign;

import com.ejemplo.mspago.comun.Fallos;
import org.springframework.cloud.openfeign.FallbackFactory;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

/** Sin la cita no se puede validar el pago: 503 (o se reenvía el 404 de ms-cita-service). */
@Component
public class CitaFeignFallback implements FallbackFactory<CitaFeign> {

    @Override
    public CitaFeign create(Throwable causa) {
        return new CitaFeign() {
            @Override
            public Map<String, Object> buscar(Long id) {
                throw Fallos.traducir(causa, "El servicio de citas");
            }

            @Override
            public List<Map<String, Object>> buscarVarias(List<Long> ids) {
                throw Fallos.traducir(causa, "El servicio de citas");
            }
        };
    }
}
