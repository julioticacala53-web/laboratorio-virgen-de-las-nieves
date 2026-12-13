package com.ejemplo.msresultado.feign;

import com.ejemplo.msresultado.comun.Fallos;
import com.ejemplo.msresultado.dto.CitaDto;
import com.ejemplo.msresultado.dto.EventoCita;
import org.springframework.cloud.openfeign.FallbackFactory;
import org.springframework.stereotype.Component;

import java.util.List;

/** Sin la cita no se puede armar ni cambiar un resultado: 503 (o se reenvía el error 4xx de ms-cita-service). */
@Component
public class CitaFeignFallback implements FallbackFactory<CitaFeign> {

    @Override
    public CitaFeign create(Throwable causa) {
        return new CitaFeign() {
            @Override
            public CitaDto buscar(Long id) {
                throw Fallos.traducir(causa, "El servicio de citas");
            }

            @Override
            public List<CitaDto> casosDelMedico(Long medicoId, String q) {
                throw Fallos.traducir(causa, "El servicio de citas");
            }

            @Override
            public CitaDto registrarEvento(Long id, EventoCita evento) {
                throw Fallos.traducir(causa, "El servicio de citas");
            }
        };
    }
}
