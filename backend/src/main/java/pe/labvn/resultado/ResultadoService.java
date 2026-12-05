package pe.labvn.resultado;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;
import pe.labvn.analisis.Analisis;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.cita.Cita;
import pe.labvn.cita.CitaRepository;
import pe.labvn.cita.EstadoCita;
import pe.labvn.correo.CorreoService;
import pe.labvn.resultado.ResultadoDtos.*;
import pe.labvn.usuario.Rol;
import pe.labvn.usuario.Usuario;

import java.security.SecureRandom;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.Period;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ResultadoService {

    private final ResultadoRepository resultados;
    private final CitaRepository citas;
    private final AuditoriaService auditoria;
    private final CorreoService correo;
    private static final SecureRandom RANDOM = new SecureRandom();

    /**
     * Informe de una cita con control de acceso por rol (RF-01.2, RF-05.10, RF-06):
     * paciente → solo los suyos y publicados; médico → solo casos asignados y publicados; personal → todos.
     */
    @Transactional(readOnly = true)
    public Resultado accesible(Long citaId, Usuario quien) {
        Resultado r = resultados.findByCitaId(citaId).orElse(null);
        Cita c = r == null ? null : r.getCita();
        boolean ok = r != null && switch (quien.getRol()) {
            case PACIENTE -> c.getPaciente().getId().equals(quien.getId()) && r.validado();
            case MEDICO -> c.getMedico() != null && c.getMedico().getId().equals(quien.getId()) && r.validado();
            case PERSONAL, ADMIN -> true;
        };
        // Misma respuesta si no existe o no tiene permiso: no se revela qué citas existen
        if (!ok) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Resultado no disponible");
        return r;
    }

    @Transactional(readOnly = true)
    public InformeDto informe(Long citaId, Usuario quien) {
        Resultado r = accesible(citaId, quien);
        auditoria.registrar(quien, "RESULTADO_CONSULTADO", r.getCita().getCodigo() + (quien.getRol() == Rol.PACIENTE ? "" : " · paciente DNI " + r.getCita().getPaciente().getDni()));
        return armar(r);
    }

    InformeDto armar(Resultado r) {
        Cita c = r.getCita();
        List<Resultado> historial = resultados.findByCitaPacienteIdAndValidadoEnIsNotNullOrderByCitaFechaHoraAsc(c.getPaciente().getId());
        List<ItemDto> items = r.getItems().stream().map(i -> ItemDto.of(i, historial.stream()
                .filter(h -> h.getCita().getFechaHora().isBefore(c.getFechaHora()))
                .flatMap(h -> h.getItems().stream())
                .filter(x -> x.getPrueba().equalsIgnoreCase(i.getPrueba()))
                .reduce((a, b) -> b).orElse(null))).toList();
        Usuario p = c.getPaciente();
        return new InformeDto(c.getId(), c.getCodigo(), c.getCodigoMuestra(), nombres(c), p.getNombreCompleto(), p.getDni(),
                edad(p.getFechaNacimiento(), c.getFechaHora().toLocalDate()), p.getSexo(), c.getFechaHora(),
                c.getMedico() == null ? c.getMedicoSolicitante() : c.getMedico().getNombreFirma(),
                r.getRegistradoPor(), r.getRegistradoEn(), r.getValidadoPor(), r.getValidadoCargo(), r.getValidadoEn(),
                r.getCodigoVerificacion(), r.validado(), r.getObservacion(),
                items.stream().filter(i -> i.bandera() != 0).count(), items);
    }

    static Integer edad(LocalDate nac, LocalDate al) {
        return nac == null ? null : Period.between(nac, al).getYears();
    }

    /** Series de las pruebas con 2 o más mediciones publicadas (gráfico de evolución del paciente). */
    @Transactional(readOnly = true)
    public List<SerieDto> evolucion(Long pacienteId) {
        var porPrueba = new LinkedHashMap<String, List<ResultadoItem>>();
        for (Resultado r : resultados.findByCitaPacienteIdAndValidadoEnIsNotNullOrderByCitaFechaHoraAsc(pacienteId)) {
            for (ResultadoItem i : r.getItems()) porPrueba.computeIfAbsent(i.getPrueba(), k -> new ArrayList<>()).add(i);
        }
        return porPrueba.values().stream().filter(l -> l.size() >= 2).map(l -> {
            ResultadoItem u = l.get(l.size() - 1);
            return new SerieDto(u.getPrueba(), u.getUnidad(), ResultadoDtos.n(u.getRefMin()), ResultadoDtos.n(u.getRefMax()),
                    l.stream().map(i -> new PuntoDto(i.getResultado().getCita().getFechaHora(), ResultadoDtos.n(i.getValor()), i.bandera())).toList());
        }).toList();
    }

    /** RF-06: el médico solo ve los casos que el laboratorio le asignó. */
    @Transactional(readOnly = true)
    public List<CasoDto> casosDelMedico(Usuario medico, String q) {
        String f = q == null ? "" : q.trim().toLowerCase();
        return citas.casosDelMedico(medico, f).stream().map(c -> {
            Resultado r = c.getEstado() == EstadoCita.PUBLICADA ? resultados.findByCitaId(c.getId()).orElse(null) : null;
            return new CasoDto(c.getId(), c.getCodigo(), c.getPaciente().getNombreCompleto(), c.getPaciente().getDni(),
                    edad(c.getPaciente().getFechaNacimiento(), LocalDate.now()), nombres(c), c.getEstado().name(), c.getEstado().etiqueta,
                    c.getFechaHora(), r == null ? null : r.getValidadoEn(),
                    r == null ? null : r.getItems().stream().filter(i -> i.bandera() != 0).count());
        }).toList();
    }

    /** Plantilla para cargar resultados: los parámetros de cada análisis de la cita, con valores ya cargados si hay borrador. */
    @Transactional(readOnly = true)
    public Plantilla plantilla(Long citaId) {
        Cita c = citas.findById(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        Resultado r = resultados.findByCitaId(citaId).orElse(null);
        Map<String, ResultadoItem> previos = r == null ? Map.of()
                : r.getItems().stream().collect(Collectors.toMap(i -> i.getPrueba().toLowerCase(), i -> i, (a, b) -> a));
        List<GrupoPlantilla> grupos = c.getAnalisis().stream().map(a -> new GrupoPlantilla(a.getNombre(), a.getParametros().stream()
                .map(p -> {
                    ResultadoItem prev = previos.get(p.getNombre().toLowerCase());
                    return new ParametroPlantilla(p.getNombre(), p.getUnidad(), ResultadoDtos.n(p.getRefMin()), ResultadoDtos.n(p.getRefMax()),
                            prev == null ? null : ResultadoDtos.n(prev.getValor()));
                }).toList())).toList();
        return new Plantilla(c.getId(), c.getCodigo(), c.getCodigoMuestra(), c.getPaciente().getNombreCompleto(), c.getEstado().name(),
                r == null ? null : r.getObservacion(), r == null ? null : r.getRegistradoPor(), grupos);
    }

    /** El personal registra los valores; la cita pasa a "en validación". Mientras no se valide se puede corregir. */
    @Transactional
    public InformeDto registrar(Long citaId, NuevoResultado req, Usuario quien) {
        Cita c = citas.findWithEventosById(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        if (c.getEstado() != EstadoCita.EN_ANALISIS && c.getEstado() != EstadoCita.EN_VALIDACION)
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Solo se cargan resultados de muestras en análisis (estado actual: " + c.getEstado().etiqueta + ")");
        Set<String> nombres = new HashSet<>();
        for (NuevoItem i : req.items()) {
            if (!nombres.add(i.prueba().trim().toLowerCase())) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "La prueba «" + i.prueba() + "» está repetida");
            if (i.refMin() != null && i.refMax() != null && i.refMin().compareTo(i.refMax()) > 0)
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "En «" + i.prueba() + "» el mínimo es mayor que el máximo");
        }
        Resultado r = resultados.findByCitaId(citaId).orElseGet(Resultado::new);
        boolean nuevo = r.getId() == null;
        if (r.validado()) throw new ResponseStatusException(HttpStatus.CONFLICT, "El resultado ya fue publicado");
        r.setCita(c);
        r.setRegistradoPorId(quien.getId());
        r.setRegistradoPor(quien.getNombreFirma());
        r.setRegistradoEn(LocalDateTime.now());
        r.setObservacion(req.observacion() == null || req.observacion().isBlank() ? null : req.observacion().trim());
        r.getItems().clear();
        if (!nuevo) resultados.saveAndFlush(r);
        req.items().forEach(i -> {
            ResultadoItem it = new ResultadoItem();
            it.setPrueba(i.prueba().trim());
            it.setValor(i.valor());
            it.setUnidad(i.unidad().trim());
            it.setRefMin(i.refMin());
            it.setRefMax(i.refMax());
            r.agregar(it);
        });
        resultados.saveAndFlush(r);
        if (c.getEstado() != EstadoCita.EN_VALIDACION) c.registrar(EstadoCita.EN_VALIDACION, quien, "Resultados registrados, pendientes de validación");
        auditoria.registrar(quien, nuevo ? "RESULTADO_REGISTRADO" : "RESULTADO_CORREGIDO", c.getCodigo() + " · " + req.items().size() + " valores");
        return armar(r);
    }

    /**
     * Validación y publicación (RF-05.10 / RF-05.12). Un técnico no puede validar lo que él mismo registró
     * (control de doble verificación, ISO 15189); la dirección (ADMIN) sí puede.
     */
    @Transactional
    public InformeDto validar(Long citaId, Usuario quien) {
        Resultado r = resultados.findByCitaId(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "La cita no tiene resultados registrados"));
        Cita c = citas.findWithEventosById(citaId).orElseThrow();
        if (r.validado() || c.getEstado() != EstadoCita.EN_VALIDACION) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este resultado no está pendiente de validación");
        if (quien.getRol() == Rol.PERSONAL && quien.getId().equals(r.getRegistradoPorId()))
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Otro profesional debe validar los resultados que tú registraste (doble verificación)");
        String codigo = nuevoCodigoVerificacion();
        if (resultados.validar(r.getId(), quien.getId(), quien.getNombreFirma(), cargo(quien), LocalDateTime.now(), codigo) != 1)
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Este resultado ya fue validado");
        r = resultados.findByCitaId(citaId).orElseThrow();
        c = citas.findWithEventosById(citaId).orElseThrow();
        c.registrar(EstadoCita.PUBLICADA, quien, "Resultado validado y publicado");
        auditoria.registrar(quien, "RESULTADO_VALIDADO", c.getCodigo() + " · verificación " + r.getCodigoVerificacion());

        Usuario p = c.getPaciente();
        correo.enviar(p.getEmail(), "Tu resultado está listo", "Tu resultado está listo", "Hola, " + p.getNombres() + ":",
                new String[]{"El resultado de tu orden " + c.getCodigo() + " (" + nombres(c) + ") ya fue validado por nuestro equipo.",
                        "Ingresa al portal para verlo y descargarlo en PDF."},
                "Ver mi resultado", correo.url("/resultados/" + c.getId()),
                "Por tu privacidad, este correo no incluye valores. Recuerda revisar tus resultados con tu médico.");
        if (c.getMedico() != null) {
            Usuario m = c.getMedico();
            correo.enviar(m.getEmail(), "Resultado publicado " + c.getCodigo(), "Resultado disponible", "Hola, " + m.getNombreFirma() + ":",
                    new String[]{"Ya está publicado el resultado de la orden " + c.getCodigo() + " asignada a usted."},
                    "Abrir el caso", correo.url("/resultados/" + c.getId()), "Por confidencialidad, este correo no incluye datos clínicos.");
        }
        return armar(r);
    }

    /** Devuelve un resultado a análisis (p. ej. valor dudoso: repetir la prueba). */
    @Transactional
    public void devolver(Long citaId, String nota, Usuario quien) {
        Cita c = citas.findWithEventosById(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        if (c.getEstado() != EstadoCita.EN_VALIDACION) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este resultado no está pendiente de validación");
        if (nota == null || nota.isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Indica qué se debe revisar");
        c.registrar(EstadoCita.EN_ANALISIS, quien, "Devuelto a análisis: " + nota.trim());
        auditoria.registrar(quien, "RESULTADO_DEVUELTO", c.getCodigo() + " · " + nota.trim());
    }

    /** Verificación pública de autenticidad de un PDF (no muestra valores clínicos). */
    @Transactional(readOnly = true)
    public Verificacion verificarPublico(String codigo) {
        String cod = codigo == null ? "" : codigo.trim().toUpperCase();
        if (!cod.matches("^[A-Z0-9]{10}$")) return new Verificacion(false, null, null, null, null, null, null);
        return resultados.findByCodigoVerificacion(cod).filter(Resultado::validado).map(r -> {
            Usuario p = r.getCita().getPaciente();
            String iniciales = (p.getNombres() + " " + p.getApellidos()).chars().filter(Character::isUpperCase)
                    .mapToObj(ch -> (char) ch + ".").collect(Collectors.joining(" "));
            return new Verificacion(true, r.getCita().getCodigo(), iniciales + " · DNI ****" + p.getDni().substring(4),
                    nombres(r.getCita()), r.getCita().getFechaHora().toLocalDate(), r.getValidadoEn(), r.getValidadoPor());
        }).orElse(new Verificacion(false, null, null, null, null, null, null));
    }

    static String cargo(Usuario u) {
        String c = u.getCargo() != null ? u.getCargo() : u.getRol() == Rol.ADMIN ? "Dirección del laboratorio" : "Personal del laboratorio";
        return u.getColegiatura() != null ? c + " · " + u.getColegiatura() : c;
    }

    private String nuevoCodigoVerificacion() {
        String abc = "ACDEFGHJKMNPQRTUVWXY3479";
        String c;
        do {
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < 10; i++) sb.append(abc.charAt(RANDOM.nextInt(abc.length())));
            c = sb.toString();
        } while (resultados.existsByCodigoVerificacion(c));
        return c;
    }

    static String nombres(Cita c) {
        return c.getAnalisis().stream().map(Analisis::getNombre).collect(Collectors.joining(", "));
    }

}
