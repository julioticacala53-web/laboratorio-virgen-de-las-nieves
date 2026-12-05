package pe.labvn.cita;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import pe.labvn.cita.CitaDtos.CitaDto;
import pe.labvn.cita.CitaDtos.NuevaCita;
import pe.labvn.common.UsuarioActual;
import pe.labvn.pago.PagoService;
import pe.labvn.resultado.InformeService;
import pe.labvn.resultado.ResultadoDtos.InformeDto;
import pe.labvn.resultado.ResultadoDtos.SerieDto;
import pe.labvn.resultado.ResultadoService;

import java.util.List;

/** Todo lo del paciente se filtra por su propia cuenta (RF-01.2). */
@RestController
@RequestMapping("/api/paciente")
@RequiredArgsConstructor
public class PacienteController {

    private final CitaService citas;
    private final ResultadoService resultados;
    private final InformeService informes;
    private final PagoService pagos;
    private final UsuarioActual actual;

    @GetMapping("/citas")
    public List<CitaDto> misCitas() {
        return citas.delPaciente(actual.get());
    }

    @GetMapping("/citas/{id}")
    public CitaDto detalle(@PathVariable Long id) {
        return citas.detalleDelPaciente(actual.get(), id);
    }

    @PostMapping("/citas")
    @ResponseStatus(HttpStatus.CREATED)
    public CitaDto reservar(@Valid @RequestBody NuevaCita req) {
        return citas.reservar(actual.get(), req);
    }

    @PatchMapping("/citas/{id}/cancelar")
    public CitaDto cancelar(@PathVariable Long id) {
        return citas.cancelar(actual.get(), id);
    }

    @PostMapping(value = "/pagos/{citaId}", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public CitaDto reportarYape(@PathVariable Long citaId, @RequestParam String operacion, @RequestParam String celular,
                                @RequestParam(required = false) MultipartFile captura) {
        return pagos.reportarYape(actual.get(), citaId, operacion, celular, captura);
    }

    @GetMapping("/evolucion")
    public List<SerieDto> evolucion() {
        return resultados.evolucion(actual.get().getId());
    }

    @GetMapping("/resultados/{citaId}")
    public InformeDto informe(@PathVariable Long citaId) {
        return resultados.informe(citaId, actual.get());
    }

    @GetMapping("/resultados/{citaId}/pdf")
    public ResponseEntity<byte[]> pdf(@PathVariable Long citaId) {
        return informes.pdf(citaId, actual.get());
    }
}
