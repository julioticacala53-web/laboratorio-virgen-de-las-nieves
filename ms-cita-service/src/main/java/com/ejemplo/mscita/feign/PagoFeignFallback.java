package com.ejemplo.mscita.feign;

import com.ejemplo.mscita.comun.Fallos;
import com.ejemplo.mscita.dto.CitaDtos.CobroSede;
import com.ejemplo.mscita.dto.CitaDtos.PagoNuevo;
import com.ejemplo.mscita.dto.PagoDto;
import org.springframework.cloud.openfeign.FallbackFactory;
import org.springframework.stereotype.Component;

import java.util.List;

/**
 * Circuit Breaker de pagos. Las consultas responden un valor por defecto (sin datos de pago);
 * las operaciones que cambian el pago no se pueden inventar: se avisa al usuario (503) o se reenvía su error (4xx).
 */
@Component
public class PagoFeignFallback implements FallbackFactory<PagoFeign> {

    @Override
    public PagoFeign create(Throwable causa) {
        return new PagoFeign() {
            @Override
            public PagoDto crear(PagoNuevo pago) {
                throw Fallos.traducir(causa, "El servicio de pagos");
            }

            @Override
            public List<PagoDto> deCitas(List<Long> citaIds) {
                return List.of();
            }

            @Override
            public PagoDto cobrarEnSede(Long citaId, CobroSede cobro) {
                throw Fallos.traducir(causa, "El servicio de pagos");
            }

            @Override
            public long porConfirmar() {
                return 0;
            }
        };
    }
}
