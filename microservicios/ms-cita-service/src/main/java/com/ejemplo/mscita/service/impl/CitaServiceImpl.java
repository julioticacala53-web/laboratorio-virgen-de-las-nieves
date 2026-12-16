package com.ejemplo.mscita.service.impl;

import com.ejemplo.mscita.comun.Auditar;
import com.ejemplo.mscita.comun.CorreoService;
import com.ejemplo.mscita.comun.SesionUsuario;
import com.ejemplo.mscita.dto.AnalisisDto;
import com.ejemplo.mscita.dto.CitaDtos.*;
import com.ejemplo.mscita.dto.PagoDto;
import com.ejemplo.mscita.dto.UsuarioDto;
import com.ejemplo.mscita.entity.Cita;
import com.ejemplo.mscita.entity.EstadoCita;
import com.ejemplo.mscita.entity.Modalidad;
import com.ejemplo.mscita.feign.AnalisisFeign;
import com.ejemplo.mscita.feign.PagoFeign;
import com.ejemplo.mscita.feign.UsuarioFeign;
import com.ejemplo.mscita.repository.CitaRepository;
import com.ejemplo.mscita.service.CitaService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.math.BigDecimal;
import java.security.SecureRandom;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * Reservas y flujo de la muestra. Los análisis, el pago y los datos del usuario se piden por OpenFeign
 * a ms-analisis-service, ms-pago-service y ms-usuario-service (cada uno con su Circuit Breaker).
 */
@Service
@RequiredArgsConstructor
public class CitaServiceImpl implements CitaService {

    public static final BigDecimal RECARGO_DOMICILIO = new BigDecimal("15.00");
    public static final LocalTime APERTURA = LocalTime.of(7, 0);
    public static final LocalTime CIERRE = LocalTime.of(11, 0);
    public static final Map<Modalidad, Integer> CUPOS = Map.of(Modalidad.SEDE, 2, Modalidad.DOMICILIO, 1);
    static final int MAX_DIAS = 30;
    static final int MAX_PENDIENTES = 3;
    static final DateTimeFormatter FECHA_LARGA = DateTimeFormatter.ofPattern("EEEE d 'de' MMMM, h:mm a", Locale.of("es", "PE"));
    private static final SecureRandom RANDOM = new SecureRandom();

    private final CitaRepository citaRepository;
    private final AnalisisFeign analisisFeign;
    private final PagoFeign pagoFeign;
    private final UsuarioFeign usuarioFeign;
    private final Auditar auditoria;
    private final CorreoService correo;

    // ===================== Paciente =====================

    @Override
    @Transactional
    public CitaDto reservar(SesionUsuario paciente, NuevaCita req) {
        LocalDateTime fh = req.fechaHora().withSecond(0).withNano(0);
        LocalTime h = fh.toLocalTime();
        if (h.isBefore(APERTURA) || h.isAfter(CIERRE) || fh.getDayOfWeek().getValue() == 7 || fh.getMinute() % 30 != 0)
            throw error(HttpStatus.BAD_REQUEST, "La toma de muestras es de lunes a sábado, de 7:00 a 11:00, cada 30 minutos");
        if (fh.isBefore(LocalDateTime.now().plusHours(1)))
            throw error(HttpStatus.BAD_REQUEST, "Reserva con al menos una hora de anticipación");
        if (fh.toLocalDate().isAfter(LocalDate.now().plusDays(MAX_DIAS)))
            throw error(HttpStatus.BAD_REQUEST, "Solo se puede reservar hasta " + MAX_DIAS + " días adelante");

        // Feign → ms-analisis-service (LoadBalancer entre sus 2 instancias)
        List<Long> ids = new ArrayList<>(new LinkedHashSet<>(req.analisisIds()));
        List<AnalisisDto> elegidos = analisisFeign.buscarVarios(ids);
        if (elegidos.stream().anyMatch(a -> !a.disponible()))
            throw error(HttpStatus.SERVICE_UNAVAILABLE, "El catálogo de análisis no está disponible en este momento. Inténtalo en unos minutos.");
        elegidos = elegidos.stream().filter(AnalisisDto::activo).toList();
        if (elegidos.size() != ids.size()) throw error(HttpStatus.BAD_REQUEST, "Algún análisis elegido ya no está disponible");
        List<String> conOrden = elegidos.stream().filter(AnalisisDto::requiereOrden).map(AnalisisDto::nombre).toList();
        if (!conOrden.isEmpty() && !req.tieneOrden())
            throw error(HttpStatus.BAD_REQUEST, "Estos análisis requieren orden médica: " + String.join(", ", conOrden) + ". Confirma que la tienes.");

        String direccion = req.direccion() == null ? null : req.direccion().trim();
        if (req.modalidad() == Modalidad.DOMICILIO && (direccion == null || direccion.length() < 8))
            throw error(HttpStatus.BAD_REQUEST, "Escribe la dirección completa para la toma a domicilio");
        if (req.modalidad() == Modalidad.SEDE) direccion = null;

        // Bloqueo por horario: dos personas no pueden tomar el último cupo a la vez
        citaRepository.bloquear(fh.toLocalDate().toEpochDay() * 10_000 + h.getHour() * 100L + h.getMinute());
        if (citaRepository.countByFechaHoraAndModalidadAndEstadoNot(fh, req.modalidad(), EstadoCita.CANCELADA) >= CUPOS.get(req.modalidad()))
            throw error(HttpStatus.CONFLICT, "Ese horario se acaba de llenar, elige otro");
        if (citaRepository.existsByPacienteIdAndFechaHoraAndEstadoNot(paciente.id(), fh, EstadoCita.CANCELADA))
            throw error(HttpStatus.CONFLICT, "Ya tienes una cita a esa hora");
        if (citaRepository.countByPacienteIdAndEstadoAndFechaHoraAfter(paciente.id(), EstadoCita.PENDIENTE, LocalDateTime.now()) >= MAX_PENDIENTES)
            throw error(HttpStatus.CONFLICT, "Ya tienes " + MAX_PENDIENTES + " citas pendientes. Cancela alguna o espera a ser atendido.");

        BigDecimal total = elegidos.stream().map(AnalisisDto::precio).reduce(BigDecimal.ZERO, BigDecimal::add);
        if (req.modalidad() == Modalidad.DOMICILIO) total = total.add(RECARGO_DOMICILIO);

        UsuarioDto u = usuarioFeign.buscarPorId(paciente.id());   // Feign → ms-usuario-service
        Cita c = new Cita();
        c.setPacienteId(u.id());
        c.setPacienteNombres(u.nombres());
        c.setPacienteApellidos(u.apellidos());
        c.setPacienteDni(u.dni());
        c.setPacienteEmail(u.email());
        c.setPacienteCelular(u.celular());
        c.setPacienteNacimiento(u.fechaNacimiento());
        c.setPacienteSexo(u.sexo());
        c.setFechaHora(fh);
        c.setModalidad(req.modalidad());
        c.setDireccion(direccion);
        c.setTieneOrden(req.tieneOrden());
        c.setMedicoSolicitante(req.medicoSolicitante() == null || req.medicoSolicitante().isBlank() ? null : req.medicoSolicitante().trim());
        c.setTotal(total);
        c.setAnalisisIds(elegidos.stream().map(AnalisisDto::id).collect(Collectors.toCollection(ArrayList::new)));
        c.setAnalisis(elegidos);
        c.setCodigo(nuevoCodigo(fh.toLocalDate()));
        c.registrar(EstadoCita.PENDIENTE, paciente.id(), paciente.nombre(), "Cita reservada en línea");
        citaRepository.saveAndFlush(c);

        // Feign → ms-pago-service. Si falla, la excepción deshace la cita (no queda una cita sin pago).
        c.setPago(pagoFeign.crear(new PagoNuevo(c.getId(), req.metodoPago(), total)));

        auditoria.registrar(paciente, "CITA_RESERVADA", c.getCodigo() + " · " + fh + " · " + req.modalidad() + " · S/ " + total);
        avisarReserva(c);
        return CitaDto.of(c);
    }

    private void avisarReserva(Cita c) {
        int ayuno = c.getAnalisis().stream().mapToInt(AnalisisDto::ayunoHoras).max().orElse(0);
        List<String> ps = new ArrayList<>();
        ps.add("Tu cita " + c.getCodigo() + " quedó reservada para el " + c.getFechaHora().format(FECHA_LARGA) + ", "
                + (c.getModalidad() == Modalidad.SEDE ? "en nuestra sede principal." : "a domicilio en: " + c.getDireccion() + "."));
        ps.add("Análisis: " + c.getAnalisis().stream().map(AnalisisDto::nombre).collect(Collectors.joining(", ")) + ". Total: S/ " + c.getTotal() + ".");
        ps.add(ayuno > 0 ? "Importante: ven con " + ayuno + " horas de ayuno (puedes tomar agua)." : "Estos análisis no requieren ayuno.");
        if (c.isTieneOrden()) ps.add("Recuerda traer tu orden médica.");
        String metodo = c.getPago().metodo();
        ps.add(!"SEDE".equals(metodo)
                ? "Elegiste pagar con " + switch (metodo) { case "PLIN" -> "Plin"; case "TRANSFERENCIA" -> "transferencia bancaria"; default -> "Yape"; }
                        + ": desde tu cuenta registra el número de operación para que confirmemos tu pago."
                : "Pagarás en la sede (o al personal que visite tu domicilio) antes de la toma de muestra.");
        correo.enviar(c.getPacienteEmail(), "Cita reservada " + c.getCodigo(), "Tu cita está reservada", "Hola, " + c.getPacienteNombres() + ":",
                ps.toArray(String[]::new), "Ver mi cita", correo.url("/paciente"), "Lleva tu DNI. Si no puedes asistir, cancela la cita desde tu cuenta.");
    }

    @Override
    @Transactional(readOnly = true)
    public List<CitaDto> delPaciente(Long pacienteId) {
        return dtos(citaRepository.findByPacienteIdOrderByFechaHoraDesc(pacienteId), false);
    }

    @Override
    @Transactional(readOnly = true)
    public CitaDto detalleDelPaciente(SesionUsuario paciente, Long id) {
        Cita c = citaRepository.findById(id).filter(x -> x.getPacienteId().equals(paciente.id()))
                .orElseThrow(() -> error(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        return dto(c, true);
    }

    @Override
    @Transactional
    public CitaDto cancelar(SesionUsuario paciente, Long id) {
        Cita c = citaRepository.findById(id).filter(x -> x.getPacienteId().equals(paciente.id()))
                .orElseThrow(() -> error(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        if (c.getEstado() != EstadoCita.PENDIENTE)
            throw error(HttpStatus.CONFLICT, "Solo se pueden cancelar citas que aún no fueron atendidas");
        completar(List.of(c));
        boolean pagada = c.getPago() != null && c.getPago().confirmado();
        c.registrar(EstadoCita.CANCELADA, paciente.id(), paciente.nombre(), "Cancelada por el paciente" + (pagada ? " (pago confirmado: coordinar devolución)" : ""));
        auditoria.registrar(paciente, "CITA_CANCELADA", c.getCodigo());
        return CitaDto.of(c);
    }

    /** Horas sin cupo en un día (para tacharlas al reservar). */
    @Override
    @Transactional(readOnly = true)
    public List<String> ocupados(LocalDate dia, Modalidad modalidad) {
        DateTimeFormatter hm = DateTimeFormatter.ofPattern("H:mm");
        Map<LocalTime, Long> porHora = citaRepository.findByFechaHoraBetweenAndModalidadAndEstadoNot(dia.atStartOfDay(), dia.plusDays(1).atStartOfDay(), modalidad, EstadoCita.CANCELADA)
                .stream().collect(Collectors.groupingBy(c -> c.getFechaHora().toLocalTime(), Collectors.counting()));
        List<String> r = new ArrayList<>();
        porHora.forEach((h, n) -> { if (n >= CUPOS.get(modalidad)) r.add(h.format(hm)); });
        // Hoy: las horas que ya pasaron (o en menos de 1 hora) tampoco se pueden reservar
        if (dia.equals(LocalDate.now())) {
            for (LocalTime t = APERTURA; !t.isAfter(CIERRE); t = t.plusMinutes(30))
                if (dia.atTime(t).isBefore(LocalDateTime.now().plusHours(1))) r.add(t.format(hm));
        }
        return r.stream().distinct().sorted(Comparator.comparing(s -> LocalTime.parse(s, hm))).toList();
    }

    // ===================== Personal del laboratorio =====================

    @Override
    @Transactional(readOnly = true)
    public List<CitaDto> delDia(LocalDate dia) {
        return dtos(citaRepository.findByFechaHoraBetweenOrderByFechaHoraAsc(dia.atStartOfDay(), dia.plusDays(1).atStartOfDay()), false);
    }

    @Override
    @Transactional(readOnly = true)
    public List<CitaDto> porEstados(Collection<EstadoCita> estados) {
        return dtos(citaRepository.findByEstadoInOrderByFechaHoraAsc(estados), false);
    }

    @Override
    @Transactional(readOnly = true)
    public CitaDto detalle(Long id) {
        return dto(buscar(id), true);
    }

    /** Transiciones manuales permitidas. EN_VALIDACION y PUBLICADA se alcanzan cargando y validando el resultado. */
    @Override
    @Transactional
    public CitaDto cambiarEstado(Long id, CambioEstado req, SesionUsuario quien) {
        Cita c = buscar(id);
        completar(List.of(c));
        EstadoCita de = c.getEstado(), a = req.estado();
        String nota = req.nota() == null || req.nota().isBlank() ? null : req.nota().trim();
        boolean ok = (de == EstadoCita.PENDIENTE && (a == EstadoCita.RECIBIDA || a == EstadoCita.CANCELADA))
                || (de == EstadoCita.RECIBIDA && a == EstadoCita.EN_ANALISIS);
        if (!ok) throw error(HttpStatus.CONFLICT, "No se puede pasar de «" + de.etiqueta + "» a «" + a.etiqueta + "»");
        if (a == EstadoCita.CANCELADA && nota == null) throw error(HttpStatus.BAD_REQUEST, "Indica el motivo de la cancelación");

        if (a == EstadoCita.RECIBIDA) {
            if (c.getPago() == null) throw error(HttpStatus.SERVICE_UNAVAILABLE, "El servicio de pagos no está disponible en este momento. Inténtalo en unos minutos.");
            if (!c.getPago().confirmado()) {
                if (!Boolean.TRUE.equals(req.cobroEnSede()))
                    throw error(HttpStatus.CONFLICT, "El pago no está confirmado. Confirma el pago en línea (en Pagos) o registra el cobro en sede.");
                // Feign → ms-pago-service: registra el cobro (y su auditoría)
                c.setPago(pagoFeign.cobrarEnSede(c.getId(), new CobroSede(quien.id(), quien.email(), quien.nombre(), c.getCodigo())));
            }
            c.setCodigoMuestra(nuevoCodigoMuestra(LocalDate.now()));
            nota = (nota == null ? "" : nota + " · ") + "Código de muestra " + c.getCodigoMuestra();
        }
        c.registrar(a, quien.id(), quien.nombre(), nota);
        auditoria.registrar(quien, "ESTADO_CAMBIADO", c.getCodigo() + ": " + de + " → " + a + (nota == null ? "" : " (" + nota + ")"));
        if (a == EstadoCita.CANCELADA) {
            correo.enviar(c.getPacienteEmail(), "Cita " + c.getCodigo() + " cancelada", "Tu cita fue cancelada", "Hola, " + c.getPacienteNombres() + ":",
                    new String[]{"El laboratorio canceló tu cita " + c.getCodigo() + " del " + c.getFechaHora().format(FECHA_LARGA) + ".", "Motivo: " + req.nota().trim()},
                    "Reservar otra fecha", correo.url("/cita"), "Si tenías un pago confirmado, nos comunicaremos contigo para la devolución.");
        }
        return CitaDto.of(c, true);
    }

    /** RF-06: el laboratorio asigna explícitamente qué médico puede ver el caso. */
    @Override
    @Transactional
    public CitaDto asignarMedico(Long id, Long medicoId, SesionUsuario quien) {
        Cita c = buscar(id);
        if (c.getEstado() == EstadoCita.CANCELADA) throw error(HttpStatus.CONFLICT, "La cita está cancelada");
        if (Objects.equals(c.getMedicoId(), medicoId)) return dto(c, true);
        UsuarioDto m = null;
        if (medicoId != null) {
            m = usuarioFeign.buscarPorId(medicoId);   // Feign → ms-usuario-service
            if (!"MEDICO".equals(m.rol()) || !m.activo()) throw error(HttpStatus.BAD_REQUEST, "Médico no válido");
        }
        String antes = c.getMedicoNombre();
        c.setMedicoId(m == null ? null : m.id());
        c.setMedicoNombre(m == null ? null : m.nombreFirma());
        c.setMedicoEmail(m == null ? null : m.email());
        c.setMedicoCmp(m == null ? null : m.cmp());
        auditoria.registrar(quien, "MEDICO_ASIGNADO", c.getCodigo() + ": " + (antes == null ? "ninguno" : antes)
                + " → " + (m == null ? "ninguno" : m.nombreFirma() + " (CMP " + m.cmp() + ")"));
        if (m != null) {
            correo.enviar(m.email(), "Nuevo caso asignado", "Se te asignó un caso", "Hola, " + m.nombreFirma() + ":",
                    new String[]{"El laboratorio te asignó la orden " + c.getCodigo() + ".",
                            c.getEstado() == EstadoCita.PUBLICADA ? "El resultado ya está publicado y puedes revisarlo en el portal."
                                    : "Te avisaremos por correo cuando el resultado esté validado."},
                    "Abrir mis casos", correo.url("/medico"), "Por confidencialidad, este correo no incluye datos clínicos.");
        }
        return dto(c, true);
    }

    @Override
    @Transactional(readOnly = true)
    public ResumenDto resumen(LocalDate dia) {
        List<Cita> hoy = citaRepository.findByFechaHoraBetweenOrderByFechaHoraAsc(dia.atStartOfDay(), dia.plusDays(1).atStartOfDay())
                .stream().filter(c -> c.getEstado() != EstadoCita.CANCELADA).toList();
        completar(hoy);
        List<Cita> rango = citaRepository.findByFechaHoraBetweenOrderByFechaHoraAsc(dia.minusDays(6).atStartOfDay(), dia.plusDays(1).atStartOfDay());
        List<DiaDto> semana = new ArrayList<>();
        for (int i = 6; i >= 0; i--) {
            LocalDate d = dia.minusDays(i);
            semana.add(new DiaDto(d, rango.stream().filter(c -> c.getEstado() != EstadoCita.CANCELADA && c.getFechaHora().toLocalDate().equals(d)).count()));
        }
        return new ResumenDto(hoy.size(),
                hoy.stream().filter(c -> c.getEstado() == EstadoCita.PENDIENTE).count(),
                hoy.stream().filter(c -> c.getEstado() == EstadoCita.RECIBIDA || c.getEstado() == EstadoCita.EN_ANALISIS).count(),
                citaRepository.countByEstado(EstadoCita.EN_VALIDACION),
                pagoFeign.porConfirmar(),
                hoy.stream().filter(c -> c.getEstado() == EstadoCita.PUBLICADA).count(),
                hoy.stream().filter(c -> c.getModalidad() == Modalidad.DOMICILIO).count(),
                hoy.stream().filter(c -> c.getPago() != null && c.getPago().confirmado())
                        .map(Cita::getTotal).reduce(BigDecimal.ZERO, BigDecimal::add),
                semana);
    }

    // ===================== Para otros microservicios =====================

    @Override
    @Transactional(readOnly = true)
    public List<CitaDto> buscarVarias(Collection<Long> ids) {
        return dtos(citaRepository.findByIdIn(ids), false);
    }

    @Override
    @Transactional(readOnly = true)
    public List<CitaDto> casosDelMedico(Long medicoId, String q) {
        return dtos(citaRepository.casosDelMedico(medicoId, q == null ? "" : q.trim().toLowerCase()), false);
    }

    @Override
    @Transactional(readOnly = true)
    public Map<Long, Long> conteoPorPaciente(Collection<Long> pacienteIds) {
        Map<Long, Long> r = new HashMap<>();
        if (!pacienteIds.isEmpty())
            citaRepository.contarPorPaciente(pacienteIds).forEach(f -> r.put((Long) f[0], (Long) f[1]));
        return r;
    }

    /** ms-resultado-service avisa que cargó, validó o devolvió un resultado. Solo se aceptan esas transiciones. */
    @Override
    @Transactional
    public CitaDto registrarEvento(Long id, NuevoEvento ev) {
        Cita c = buscar(id);
        EstadoCita de = c.getEstado(), a = ev.estado();
        boolean ok = (a == EstadoCita.EN_VALIDACION && (de == EstadoCita.EN_ANALISIS || de == EstadoCita.EN_VALIDACION))
                || (de == EstadoCita.EN_VALIDACION && (a == EstadoCita.PUBLICADA || a == EstadoCita.EN_ANALISIS));
        if (!ok) throw error(HttpStatus.CONFLICT, "No se puede pasar de «" + de.etiqueta + "» a «" + a.etiqueta + "»");
        if (de != a) c.registrar(a, ev.usuarioId(), ev.usuarioNombre(), ev.nota());
        return dto(c, true);
    }

    // ===================== Ayudas =====================

    private Cita buscar(Long id) {
        return citaRepository.findById(id).orElseThrow(() -> error(HttpStatus.NOT_FOUND, "Cita no encontrada"));
    }

    private CitaDto dto(Cita c, boolean conEventos) {
        completar(List.of(c));
        return CitaDto.of(c, conEventos);
    }

    private List<CitaDto> dtos(List<Cita> lista, boolean conEventos) {
        completar(lista);
        return lista.stream().map(c -> CitaDto.of(c, conEventos)).toList();
    }

    /** Llena los campos @Transient con 2 llamadas Feign por lista (no una por cita). */
    private void completar(List<Cita> lista) {
        if (lista.isEmpty()) return;
        List<Long> ids = lista.stream().flatMap(c -> c.getAnalisisIds().stream()).distinct().toList();
        Map<Long, AnalisisDto> analisis = ids.isEmpty() ? Map.of()
                : analisisFeign.buscarVarios(ids).stream().collect(Collectors.toMap(AnalisisDto::id, Function.identity(), (x, y) -> x));
        Map<Long, PagoDto> pagos = pagoFeign.deCitas(lista.stream().map(Cita::getId).toList()).stream()
                .collect(Collectors.toMap(PagoDto::citaId, Function.identity(), (x, y) -> x));
        for (Cita c : lista) {
            c.setAnalisis(c.getAnalisisIds().stream().map(i -> analisis.getOrDefault(i, AnalisisDto.noDisponible(i))).toList());
            c.setPago(pagos.get(c.getId()));
        }
    }

    /** Orden legible: VN-AAMM-#### */
    private String nuevoCodigo(LocalDate fecha) {
        String prefijo = "VN-" + fecha.format(DateTimeFormatter.ofPattern("yyMM")) + "-";
        citaRepository.bloquear(prefijo.hashCode());
        return prefijo + String.format("%04d", citaRepository.countByCodigoStartingWith(prefijo) + 1);
    }

    /** Código único de muestra (RF-04.7): M-AAMMDD-XXXX, impreso en la etiqueta del tubo. */
    private String nuevoCodigoMuestra(LocalDate fecha) {
        String abc = "ACDEFGHJKMNPQRTUVWXY3479";
        String c;
        do {
            StringBuilder sb = new StringBuilder("M-").append(fecha.format(DateTimeFormatter.ofPattern("yyMMdd"))).append('-');
            for (int i = 0; i < 4; i++) sb.append(abc.charAt(RANDOM.nextInt(abc.length())));
            c = sb.toString();
        } while (citaRepository.existsByCodigoMuestra(c));
        return c;
    }

    static ResponseStatusException error(HttpStatus s, String m) {
        return new ResponseStatusException(s, m);
    }
}
