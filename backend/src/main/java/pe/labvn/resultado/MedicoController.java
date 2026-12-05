package pe.labvn.resultado;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import pe.labvn.common.UsuarioActual;
import pe.labvn.resultado.ResultadoDtos.CasoDto;
import pe.labvn.resultado.ResultadoDtos.InformeDto;

import java.util.List;

/** Portal del médico especialista: solo casos asignados por el laboratorio (RF-06). */
@RestController
@RequestMapping("/api/medico")
@RequiredArgsConstructor
public class MedicoController {

    private final ResultadoService resultados;
    private final InformeService informes;
    private final UsuarioActual actual;

    @GetMapping("/casos")
    public List<CasoDto> casos(@RequestParam(defaultValue = "") String q) {
        return resultados.casosDelMedico(actual.get(), q);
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
