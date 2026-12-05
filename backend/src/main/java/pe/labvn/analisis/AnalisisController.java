package pe.labvn.analisis;

import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.text.Normalizer;
import java.util.List;

/** Catálogo público de análisis (RF-02, sin cuenta). */
@RestController
@RequestMapping("/api/analisis")
@RequiredArgsConstructor
public class AnalisisController {

    private final AnalisisRepository repo;

    @GetMapping
    public List<AnalisisDto> listar(@RequestParam(required = false) String q,
                                    @RequestParam(required = false) String categoria) {
        String filtro = q == null ? "" : normalizar(q.trim());
        return repo.findByActivoTrueOrderByIdAsc().stream()
                .filter(a -> categoria == null || categoria.isBlank() || a.getCategoria().equalsIgnoreCase(categoria))
                .filter(a -> filtro.isEmpty() || normalizar(a.getNombre() + " " + a.getCategoria() + " " + a.getCodigo()).contains(filtro))
                .map(AnalisisDto::of)
                .toList();
    }

    public static String normalizar(String s) {
        return Normalizer.normalize(s.toLowerCase(), Normalizer.Form.NFD).replaceAll("\\p{M}", "");
    }
}
