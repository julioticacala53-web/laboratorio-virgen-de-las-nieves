package pe.labvn.auditoria;

import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.web.bind.annotation.*;

import pe.labvn.common.Pagina;

import java.util.Map;

@RestController
@RequestMapping("/api/admin/auditoria")
@RequiredArgsConstructor
public class AuditoriaController {
    private final AuditoriaRepository repo;
    private final AuditoriaService servicio;

    @GetMapping
    public Pagina<Auditoria> listar(@RequestParam(defaultValue = "") String accion, @RequestParam(defaultValue = "") String q,
                                  @RequestParam(defaultValue = "0") int pagina) {
        return Pagina.of(repo.buscar(accion.trim(), q.trim().toLowerCase(), PageRequest.of(Math.max(0, pagina), 30)));
    }

    @GetMapping("/verificar")
    public Map<String, Object> verificar() {
        return servicio.verificar();
    }
}
