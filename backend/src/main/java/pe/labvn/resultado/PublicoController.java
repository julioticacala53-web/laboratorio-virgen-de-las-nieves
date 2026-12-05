package pe.labvn.resultado;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pe.labvn.pago.ConfiguracionService;
import pe.labvn.resultado.ResultadoDtos.Verificacion;

import java.util.Map;

/** Endpoints públicos sin datos sensibles. */
@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class PublicoController {

    private final ResultadoService resultados;
    private final ConfiguracionService config;

    /** Comprueba que un PDF fue emitido por el laboratorio (muestra solo iniciales y DNI parcial). */
    @GetMapping("/verificar/{codigo}")
    public Verificacion verificar(@PathVariable String codigo) {
        return resultados.verificarPublico(codigo);
    }

    /** Datos para pagar con Yape. */
    @GetMapping("/info")
    public Map<String, Object> info() {
        var y = config.yape();
        return Map.of("yapeNumero", y.numero() == null ? "" : y.numero(), "yapeTitular", y.titular() == null ? "" : y.titular(),
                "yapeQr", y.tieneQr(), "recargoDomicilio", pe.labvn.cita.CitaService.RECARGO_DOMICILIO);
    }

    @GetMapping("/info/yape-qr")
    public ResponseEntity<byte[]> qr() {
        return config.qr().map(b -> Descargas.png(b, false)).orElse(ResponseEntity.notFound().build());
    }
}
