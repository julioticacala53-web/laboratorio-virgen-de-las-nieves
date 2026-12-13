package com.ejemplo.msanalisis.service.impl;

import com.ejemplo.msanalisis.comun.Auditar;
import com.ejemplo.msanalisis.comun.SesionUsuario;
import com.ejemplo.msanalisis.dto.AnalisisDto;
import com.ejemplo.msanalisis.dto.AnalisisReq;
import com.ejemplo.msanalisis.dto.AnalisisReq.ParametroReq;
import com.ejemplo.msanalisis.entity.Analisis;
import com.ejemplo.msanalisis.entity.Parametro;
import com.ejemplo.msanalisis.repository.AnalisisRepository;
import com.ejemplo.msanalisis.service.AnalisisService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.text.Normalizer;
import java.util.List;
import java.util.Optional;

@Service
@RequiredArgsConstructor
public class AnalisisServiceImpl implements AnalisisService {

    private final AnalisisRepository analisisRepository;
    private final Auditar auditoria;

    /** Catálogo público (RF-02): solo análisis activos, con filtro por texto y categoría. */
    @Override
    @Transactional(readOnly = true)
    public List<AnalisisDto> listarActivos(String q, String categoria) {
        String filtro = q == null ? "" : normalizar(q.trim());
        return analisisRepository.findByActivoTrueOrderByIdAsc().stream()
                .filter(a -> categoria == null || categoria.isBlank() || a.getCategoria().equalsIgnoreCase(categoria))
                .filter(a -> filtro.isEmpty() || normalizar(a.getNombre() + " " + a.getCategoria() + " " + a.getCodigo()).contains(filtro))
                .map(AnalisisDto::of)
                .toList();
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<AnalisisDto> buscarPorId(Long id) {
        return analisisRepository.findById(id).map(AnalisisDto::conParametros);
    }

    /** Varios análisis con sus parámetros, en el mismo orden de los ids (lo usan cita y resultado por Feign). */
    @Override
    @Transactional(readOnly = true)
    public List<AnalisisDto> buscarVarios(List<Long> ids) {
        List<Analisis> encontrados = analisisRepository.findAllById(ids);
        return ids.stream().distinct()
                .flatMap(id -> encontrados.stream().filter(a -> a.getId().equals(id)))
                .map(AnalisisDto::conParametros).toList();
    }

    @Override
    @Transactional(readOnly = true)
    public List<AnalisisDto> listarTodos() {
        return analisisRepository.findAllByOrderByIdAsc().stream().map(AnalisisDto::conParametros).toList();
    }

    @Override
    @Transactional
    public AnalisisDto crear(AnalisisReq r, SesionUsuario quien) {
        if (analisisRepository.existsByCodigo(r.codigo())) throw new ResponseStatusException(HttpStatus.CONFLICT, "Ya existe un análisis con ese código");
        Analisis a = new Analisis();
        aplicar(a, r);
        analisisRepository.save(a);
        auditoria.registrar(quien, "CATALOGO_CREADO", r.codigo() + " · " + r.nombre() + " · S/ " + r.precio());
        return AnalisisDto.conParametros(a);
    }

    @Override
    @Transactional
    public AnalisisDto actualizar(Long id, AnalisisReq r, SesionUsuario quien) {
        Analisis a = analisisRepository.findById(id).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Análisis no encontrado"));
        if (!a.getCodigo().equals(r.codigo()) && analisisRepository.existsByCodigo(r.codigo()))
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Ya existe un análisis con ese código");
        String antes = a.getCodigo() + " S/ " + a.getPrecio() + (a.isActivo() ? "" : " (inactivo)");
        aplicar(a, r);
        analisisRepository.flush();
        auditoria.registrar(quien, "CATALOGO_EDITADO", antes + " → " + r.codigo() + " S/ " + r.precio() + (r.activo() ? "" : " (inactivo)"));
        return AnalisisDto.conParametros(a);
    }

    /** DELETE: el análisis no se borra (hay citas y resultados que lo mencionan); se desactiva y deja de ofrecerse. */
    @Override
    @Transactional
    public void desactivar(Long id, SesionUsuario quien) {
        Analisis a = analisisRepository.findById(id).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Análisis no encontrado"));
        if (!a.isActivo()) return;
        a.setActivo(false);
        auditoria.registrar(quien, "CATALOGO_EDITADO", a.getCodigo() + " S/ " + a.getPrecio() + " → (inactivo)");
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
        if (a.getId() != null) analisisRepository.flush();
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

    public static String normalizar(String s) {
        return Normalizer.normalize(s.toLowerCase(), Normalizer.Form.NFD).replaceAll("\\p{M}", "");
    }
}
