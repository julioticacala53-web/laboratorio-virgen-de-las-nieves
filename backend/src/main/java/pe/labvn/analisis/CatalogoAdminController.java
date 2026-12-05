package pe.labvn.analisis;

import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.common.UsuarioActual;

import java.math.BigDecimal;
import java.util.List;

/** Mantenimiento del catálogo (la información la brinda el laboratorio). */
@RestController
@RequestMapping("/api/admin/catalogo")
@RequiredArgsConstructor
public class CatalogoAdminController {

    private final AnalisisRepository repo;
    private final AuditoriaService auditoria;
    private final UsuarioActual actual;

    public record ParametroReq(@NotBlank @Size(max = 100) String nombre, @NotBlank @Size(max = 30) String unidad,
                               BigDecimal refMin, BigDecimal refMax) {}

    public record AnalisisReq(
            @NotBlank @Pattern(regexp = "^[A-Z0-9]{2,10}$", message = "Código: 2 a 10 letras mayúsculas o números") String codigo,
            @NotBlank @Size(max = 120) String nombre,
            @NotBlank @Size(max = 60) String categoria,
            @NotNull @DecimalMin("0.00") @DecimalMax("9999.99") BigDecimal precio,
            @NotBlank @Size(max = 40) String entrega,
            @NotBlank @Size(max = 160) String preparacion,
            @Min(0) @Max(14) int ayunoHoras,
            boolean requiereOrden,
            boolean activo,
            @NotEmpty(message = "Agrega al menos un parámetro") @Valid List<ParametroReq> parametros) {}

    @GetMapping
    @Transactional(readOnly = true)
    public List<AnalisisDto> listar() {
        return repo.findAllByOrderByIdAsc().stream().map(AnalisisDto::conParametros).toList();
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    @Transactional
    public AnalisisDto crear(@Valid @RequestBody AnalisisReq r) {
        if (repo.existsByCodigo(r.codigo())) throw new ResponseStatusException(HttpStatus.CONFLICT, "Ya existe un análisis con ese código");
        Analisis a = new Analisis();
        aplicar(a, r);
        repo.save(a);
        auditoria.registrar(actual.get(), "CATALOGO_CREADO", r.codigo() + " · " + r.nombre() + " · S/ " + r.precio());
        return AnalisisDto.conParametros(a);
    }

    @PutMapping("/{id}")
    @Transactional
    public AnalisisDto editar(@PathVariable Long id, @Valid @RequestBody AnalisisReq r) {
        Analisis a = repo.findById(id).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Análisis no encontrado"));
        if (!a.getCodigo().equals(r.codigo()) && repo.existsByCodigo(r.codigo()))
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Ya existe un análisis con ese código");
        String antes = a.getCodigo() + " S/ " + a.getPrecio() + (a.isActivo() ? "" : " (inactivo)");
        aplicar(a, r);
        repo.flush();
        auditoria.registrar(actual.get(), "CATALOGO_EDITADO", antes + " → " + r.codigo() + " S/ " + r.precio() + (r.activo() ? "" : " (inactivo)"));
        return AnalisisDto.conParametros(a);
    }

    private void aplicar(Analisis a, AnalisisReq r) {
        a.setCodigo(r.codigo());
        a.setNombre(r.nombre().trim());
        a.setCategoria(r.categoria().trim());
        a.setPrecio(r.precio());
        a.setEntrega(r.entrega().trim());
        a.setPreparacion(r.preparacion().trim());
        a.setAyunoHoras(r.ayunoHoras());
        a.setRequiereOrden(r.requiereOrden());
        a.setActivo(r.activo());
        a.getParametros().clear();
        repo.flush();
        int i = 1;
        for (ParametroReq p : r.parametros()) {
            if (p.refMin() != null && p.refMax() != null && p.refMin().compareTo(p.refMax()) > 0)
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "En «" + p.nombre() + "» el mínimo es mayor que el máximo");
            Parametro x = new Parametro();
            x.setAnalisis(a);
            x.setOrden(i++);
            x.setNombre(p.nombre().trim());
            x.setUnidad(p.unidad().trim());
            x.setRefMin(p.refMin());
            x.setRefMax(p.refMax());
            a.getParametros().add(x);
        }
    }
}
