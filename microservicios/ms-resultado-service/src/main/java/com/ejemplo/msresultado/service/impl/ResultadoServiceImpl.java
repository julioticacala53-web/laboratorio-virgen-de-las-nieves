package com.ejemplo.msresultado.service.impl;

import com.ejemplo.msresultado.comun.Auditar;
import com.ejemplo.msresultado.comun.CorreoService;
import com.ejemplo.msresultado.comun.Descargas;
import com.ejemplo.msresultado.comun.SesionUsuario;
import com.ejemplo.msresultado.dto.AnalisisDto;
import com.ejemplo.msresultado.dto.CitaDto;
import com.ejemplo.msresultado.dto.EventoCita;
import com.ejemplo.msresultado.dto.ResultadoDtos;
import com.ejemplo.msresultado.dto.ResultadoDtos.*;
import com.ejemplo.msresultado.dto.UsuarioDto;
import com.ejemplo.msresultado.entity.Resultado;
import com.ejemplo.msresultado.entity.ResultadoItem;
import com.ejemplo.msresultado.feign.AnalisisFeign;
import com.ejemplo.msresultado.feign.CitaFeign;
import com.ejemplo.msresultado.feign.UsuarioFeign;
import com.ejemplo.msresultado.repository.ResultadoRepository;
import com.ejemplo.msresultado.service.PdfService;
import com.ejemplo.msresultado.service.ResultadoService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.security.SecureRandom;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.Period;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * Resultados: registro, doble verificación, publicación, PDF y verificación pública.
 * La cita, el catálogo y los datos de quien valida se piden por OpenFeign; los cambios de estado de la cita
 * los hace ms-cita-service (POST /interno/citas/{id}/eventos).
 */
@Service
@RequiredArgsConstructor
public class ResultadoServiceImpl implements ResultadoService {

    private static final SecureRandom RANDOM = new SecureRandom();

    private final ResultadoRepository resultadoRepository;
    private final CitaFeign citaFeign;
    private final AnalisisFeign analisisFeign;
    private final UsuarioFeign usuarioFeign;
    private final PdfService pdfService;
    private final Auditar auditoria;
    private final CorreoService correo;

    private record Acceso(Resultado resultado, CitaDto cita) {}

    /**
     * Informe de una cita con control de acceso por rol (RF-01.2, RF-05.10, RF-06):
     * paciente → solo los suyos y publicados; médico → solo casos asignados y publicados; personal → todos.
     */
    private Acceso accesible(Long citaId, SesionUsuario quien) {
        Resultado r = resultadoRepository.findByCitaId(citaId).orElse(null);
        boolean ok = r != null && switch (quien.rol()) {
            case "PACIENTE" -> r.getPacienteId().equals(quien.id()) && r.validado();
            case "MEDICO" -> r.validado();             // además debe ser su caso (se revisa con la cita)
            case "PERSONAL", "ADMIN" -> true;
            default -> false;
        };
        // Misma respuesta si no existe o no tiene permiso: no se revela qué citas existen
        if (!ok) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Resultado no disponible");
        CitaDto c = citaFeign.buscar(citaId);
        if ("MEDICO".equals(quien.rol()) && !quien.id().equals(c.medicoId()))
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Resultado no disponible");
        return new Acceso(r, c);
    }

    @Override
    @Transactional(readOnly = true)
    public InformeDto informe(Long citaId, SesionUsuario quien) {
        Acceso a = accesible(citaId, quien);
        auditoria.registrar(quien, "RESULTADO_CONSULTADO", a.cita().codigo() + ("PACIENTE".equals(quien.rol()) ? "" : " · paciente DNI " + a.cita().dniPaciente()));
        return armar(a.resultado(), a.cita());
    }

    /** Descarga del informe en PDF con el mismo control de acceso que la vista en pantalla. */
    @Override
    @Transactional(readOnly = true)
    public ResponseEntity<byte[]> pdf(Long citaId, SesionUsuario quien) {
        Acceso a = accesible(citaId, quien);
        InformeDto inf = armar(a.resultado(), a.cita());
        auditoria.registrar(quien, "PDF_DESCARGADO", inf.codigo());
        return Descargas.pdf(pdfService.generar(inf), "Resultado-" + inf.codigo() + ".pdf");
    }

    private InformeDto armar(Resultado r, CitaDto c) {
        List<Resultado> historial = resultadoRepository.findByPacienteIdAndValidadoEnIsNotNullOrderByCitaFechaHoraAsc(r.getPacienteId());
        List<ItemDto> items = r.getItems().stream().map(i -> ItemDto.of(i, historial.stream()
                .filter(h -> h.getCitaFechaHora().isBefore(r.getCitaFechaHora()))
                .flatMap(h -> h.getItems().stream())
                .filter(x -> x.getPrueba().equalsIgnoreCase(i.getPrueba()))
                .reduce((a, b) -> b).orElse(null))).toList();
        return new InformeDto(c.id(), c.codigo(), c.codigoMuestra(), c.nombresAnalisis(), c.paciente(), c.dniPaciente(),
                edad(c.pacienteNacimiento(), c.fechaHora().toLocalDate()), c.pacienteSexo(), c.fechaHora(),
                c.medico() == null ? c.medicoSolicitante() : c.medico(),
                r.getRegistradoPor(), r.getRegistradoEn(), r.getValidadoPor(), r.getValidadoCargo(), r.getValidadoEn(),
                r.getCodigoVerificacion(), r.validado(), r.getObservacion(),
                items.stream().filter(i -> i.bandera() != 0).count(), items);
    }

    static Integer edad(LocalDate nac, LocalDate al) {
        return nac == null ? null : Period.between(nac, al).getYears();
    }

    /** Series de las pruebas con 2 o más mediciones publicadas (gráfico de evolución del paciente). */
    @Override
    @Transactional(readOnly = true)
    public List<SerieDto> evolucion(Long pacienteId) {
        var porPrueba = new LinkedHashMap<String, List<ResultadoItem>>();
        for (Resultado r : resultadoRepository.findByPacienteIdAndValidadoEnIsNotNullOrderByCitaFechaHoraAsc(pacienteId)) {
            for (ResultadoItem i : r.getItems()) porPrueba.computeIfAbsent(i.getPrueba(), k -> new ArrayList<>()).add(i);
        }
        return porPrueba.values().stream().filter(l -> l.size() >= 2).map(l -> {
            ResultadoItem u = l.get(l.size() - 1);
            return new SerieDto(u.getPrueba(), u.getUnidad(), ResultadoDtos.n(u.getRefMin()), ResultadoDtos.n(u.getRefMax()),
                    l.stream().map(i -> new PuntoDto(i.getResultado().getCitaFechaHora(), ResultadoDtos.n(i.getValor()), i.bandera())).toList());
        }).toList();
    }

    /** RF-06: el médico solo ve los casos que el laboratorio le asignó. */
    @Override
    @Transactional(readOnly = true)
    public List<CasoDto> casosDelMedico(SesionUsuario medico, String q) {
        List<CitaDto> citas = citaFeign.casosDelMedico(medico.id(), q == null ? "" : q.trim().toLowerCase());
        Map<Long, Resultado> publicados = resultadoRepository.findByCitaIdIn(citas.stream()
                        .filter(c -> "PUBLICADA".equals(c.estado())).map(CitaDto::id).toList()).stream()
                .collect(Collectors.toMap(Resultado::getCitaId, Function.identity()));
        return citas.stream().map(c -> {
            Resultado r = publicados.get(c.id());
            return new CasoDto(c.id(), c.codigo(), c.paciente(), c.dniPaciente(), edad(c.pacienteNacimiento(), LocalDate.now()),
                    c.nombresAnalisis(), c.estado(), etiqueta(c.estado()), c.fechaHora(), r == null ? null : r.getValidadoEn(),
                    r == null ? null : r.getItems().stream().filter(i -> i.bandera() != 0).count());
        }).toList();
    }

    /** Plantilla para cargar resultados: los parámetros de cada análisis de la cita, con valores ya cargados si hay borrador. */
    @Override
    @Transactional(readOnly = true)
    public Plantilla plantilla(Long citaId) {
        CitaDto c = citaFeign.buscar(citaId);
        Resultado r = resultadoRepository.findByCitaId(citaId).orElse(null);
        Map<String, ResultadoItem> previos = r == null ? Map.of()
                : r.getItems().stream().collect(Collectors.toMap(i -> i.getPrueba().toLowerCase(), i -> i, (a, b) -> a));
        List<AnalisisDto> analisis = analisisFeign.buscarVarios(c.analisis().stream().map(AnalisisDto::id).toList());
        List<GrupoPlantilla> grupos = analisis.stream().map(a -> new GrupoPlantilla(a.nombre(), a.parametros().stream()
                .map(p -> {
                    ResultadoItem prev = previos.get(p.nombre().toLowerCase());
                    return new ParametroPlantilla(p.nombre(), p.unidad(), ResultadoDtos.n(p.refMin()), ResultadoDtos.n(p.refMax()),
                            prev == null ? null : ResultadoDtos.n(prev.getValor()));
                }).toList())).toList();
        return new Plantilla(c.id(), c.codigo(), c.codigoMuestra(), c.paciente(), c.estado(),
                r == null ? null : r.getObservacion(), r == null ? null : r.getRegistradoPor(), grupos);
    }

    /** El personal registra los valores; la cita pasa a "en validación". Mientras no se valide se puede corregir. */
    @Override
    @Transactional
    public InformeDto registrar(Long citaId, NuevoResultado req, SesionUsuario quien) {
        CitaDto c = citaFeign.buscar(citaId);
        if (!"EN_ANALISIS".equals(c.estado()) && !"EN_VALIDACION".equals(c.estado()))
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Solo se cargan resultados de muestras en análisis (estado actual: " + etiqueta(c.estado()) + ")");
        Set<String> nombres = new HashSet<>();
        for (NuevoItem i : req.items()) {
            if (!nombres.add(i.prueba().trim().toLowerCase())) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "La prueba «" + i.prueba() + "» está repetida");
            if (i.refMin() != null && i.refMax() != null && i.refMin().compareTo(i.refMax()) > 0)
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "En «" + i.prueba() + "» el mínimo es mayor que el máximo");
        }
        Resultado r = resultadoRepository.findByCitaId(citaId).orElseGet(Resultado::new);
        boolean nuevo = r.getId() == null;
        if (r.validado()) throw new ResponseStatusException(HttpStatus.CONFLICT, "El resultado ya fue publicado");
        r.setCitaId(c.id());
        r.setPacienteId(c.pacienteId());
        r.setCitaFechaHora(c.fechaHora());
        r.setRegistradoPorId(quien.id());
        r.setRegistradoPor(quien.nombre());
        r.setRegistradoEn(LocalDateTime.now());
        r.setObservacion(req.observacion() == null || req.observacion().isBlank() ? null : req.observacion().trim());
        r.getItems().clear();
        if (!nuevo) resultadoRepository.saveAndFlush(r);
        req.items().forEach(i -> {
            ResultadoItem it = new ResultadoItem();
            it.setPrueba(i.prueba().trim());
            it.setValor(i.valor());
            it.setUnidad(i.unidad().trim());
            it.setRefMin(i.refMin());
            it.setRefMax(i.refMax());
            r.agregar(it);
        });
        resultadoRepository.saveAndFlush(r);
        if (!"EN_VALIDACION".equals(c.estado()))
            c = citaFeign.registrarEvento(citaId, new EventoCita("EN_VALIDACION", quien.id(), quien.nombre(), "Resultados registrados, pendientes de validación"));
        auditoria.registrar(quien, nuevo ? "RESULTADO_REGISTRADO" : "RESULTADO_CORREGIDO", c.codigo() + " · " + req.items().size() + " valores");
        return armar(r, c);
    }

    /**
     * Validación y publicación (RF-05.10 / RF-05.12). Un técnico no puede validar lo que él mismo registró
     * (control de doble verificación, ISO 15189); la dirección (ADMIN) sí puede.
     */
    @Override
    @Transactional
    public InformeDto validar(Long citaId, SesionUsuario quien) {
        Resultado r = resultadoRepository.findByCitaId(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "La cita no tiene resultados registrados"));
        CitaDto c = citaFeign.buscar(citaId);
        if (r.validado() || !"EN_VALIDACION".equals(c.estado())) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este resultado no está pendiente de validación");
        if ("PERSONAL".equals(quien.rol()) && quien.id().equals(r.getRegistradoPorId()))
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Otro profesional debe validar los resultados que tú registraste (doble verificación)");
        String codigo = nuevoCodigoVerificacion();
        if (resultadoRepository.validar(r.getId(), quien.id(), quien.nombre(), cargo(quien), LocalDateTime.now(), codigo) != 1)
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Este resultado ya fue validado");
        Resultado v = resultadoRepository.findByCitaId(citaId).orElseThrow();
        c = citaFeign.registrarEvento(citaId, new EventoCita("PUBLICADA", quien.id(), quien.nombre(), "Resultado validado y publicado"));
        auditoria.registrar(quien, "RESULTADO_VALIDADO", c.codigo() + " · verificación " + v.getCodigoVerificacion());

        correo.enviar(c.pacienteEmail(), "Tu resultado está listo", "Tu resultado está listo", "Hola, " + c.pacienteNombres() + ":",
                new String[]{"El resultado de tu orden " + c.codigo() + " (" + c.nombresAnalisis() + ") ya fue validado por nuestro equipo.",
                        "Ingresa al portal para verlo y descargarlo en PDF."},
                "Ver mi resultado", correo.url("/resultados/" + c.id()),
                "Por tu privacidad, este correo no incluye valores. Recuerda revisar tus resultados con tu médico.");
        if (c.medicoId() != null) {
            correo.enviar(c.medicoEmail(), "Resultado publicado " + c.codigo(), "Resultado disponible", "Hola, " + c.medico() + ":",
                    new String[]{"Ya está publicado el resultado de la orden " + c.codigo() + " asignada a usted."},
                    "Abrir el caso", correo.url("/resultados/" + c.id()), "Por confidencialidad, este correo no incluye datos clínicos.");
        }
        return armar(v, c);
    }

    /** Devuelve un resultado a análisis (p. ej. valor dudoso: repetir la prueba). */
    @Override
    @Transactional
    public void devolver(Long citaId, String nota, SesionUsuario quien) {
        CitaDto c = citaFeign.buscar(citaId);
        if (!"EN_VALIDACION".equals(c.estado())) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este resultado no está pendiente de validación");
        if (nota == null || nota.isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Indica qué se debe revisar");
        citaFeign.registrarEvento(citaId, new EventoCita("EN_ANALISIS", quien.id(), quien.nombre(), "Devuelto a análisis: " + nota.trim()));
        auditoria.registrar(quien, "RESULTADO_DEVUELTO", c.codigo() + " · " + nota.trim());
    }

    /** Verificación pública de autenticidad de un PDF (no muestra valores clínicos). */
    @Override
    @Transactional(readOnly = true)
    public Verificacion verificarPublico(String codigo) {
        Verificacion no = new Verificacion(false, null, null, null, null, null, null);
        String cod = codigo == null ? "" : codigo.trim().toUpperCase();
        if (!cod.matches("^[A-Z0-9]{10}$")) return no;
        return resultadoRepository.findByCodigoVerificacion(cod).filter(Resultado::validado).map(r -> {
            CitaDto c = citaFeign.buscar(r.getCitaId());
            String iniciales = c.paciente().chars().filter(Character::isUpperCase)
                    .mapToObj(ch -> (char) ch + ".").collect(Collectors.joining(" "));
            String dni = c.dniPaciente() == null || c.dniPaciente().length() < 8 ? "" : " · DNI ****" + c.dniPaciente().substring(4);
            return new Verificacion(true, c.codigo(), iniciales + dni, c.nombresAnalisis(), c.fechaHora().toLocalDate(),
                    r.getValidadoEn(), r.getValidadoPor());
        }).orElse(no);
    }

    /** Cargo que aparece en el informe. Se pide a ms-usuario-service; si no responde, se usa uno genérico. */
    private String cargo(SesionUsuario quien) {
        UsuarioDto u = usuarioFeign.buscarPorId(quien.id());
        String c = u.cargo() != null ? u.cargo() : "ADMIN".equals(quien.rol()) ? "Dirección del laboratorio" : "Personal del laboratorio";
        return u.colegiatura() != null ? c + " · " + u.colegiatura() : c;
    }

    private static String etiqueta(String estado) {
        return switch (estado == null ? "" : estado) {
            case "PENDIENTE" -> "Reservada";
            case "RECIBIDA" -> "Muestra recibida";
            case "EN_ANALISIS" -> "En análisis";
            case "EN_VALIDACION" -> "En validación";
            case "PUBLICADA" -> "Resultado publicado";
            case "CANCELADA" -> "Cancelada";
            default -> estado;
        };
    }

    private String nuevoCodigoVerificacion() {
        String abc = "ACDEFGHJKMNPQRTUVWXY3479";
        String c;
        do {
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 10; i++) sb.append(abc.charAt(RANDOM.nextInt(abc.length())));
            c = sb.toString();
        } while (resultadoRepository.existsByCodigoVerificacion(c));
        return c;
    }
}
