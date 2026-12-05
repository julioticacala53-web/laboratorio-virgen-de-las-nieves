package pe.labvn.cita;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;
import pe.labvn.analisis.Analisis;
import pe.labvn.analisis.AnalisisRepository;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.cita.CitaDtos.*;
import pe.labvn.correo.CorreoService;
import pe.labvn.pago.Pago;
import pe.labvn.pago.PagoRepository;
import pe.labvn.usuario.Rol;
import pe.labvn.usuario.Usuario;
import pe.labvn.usuario.UsuarioRepository;

import java.math.BigDecimal;
import java.security.SecureRandom;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class CitaService {

    public static final BigDecimal RECARGO_DOMICILIO = new BigDecimal("15.00");
    public static final LocalTime APERTURA = LocalTime.of(7, 0);
    public static final LocalTime CIERRE = LocalTime.of(11, 0);
    public static final Map<Modalidad, Integer> CUPOS = Map.of(Modalidad.SEDE, 2, Modalidad.DOMICILIO, 1);
    static final int MAX_DIAS = 30;
    static final int MAX_PENDIENTES = 3;
    static final DateTimeFormatter FECHA_LARGA = DateTimeFormatter.ofPattern("EEEE d 'de' MMMM, h:mm a", Locale.of("es", "PE"));

    private final CitaRepository citas;
    private final AnalisisRepository analisis;
    private final PagoRepository pagos;
    private final UsuarioRepository usuarios;
    private final AuditoriaService auditoria;
    private final CorreoService correo;
    private static final SecureRandom RANDOM = new SecureRandom();

    // ===================== Paciente =====================

    @Transactional
    public CitaDto reservar(Usuario paciente, NuevaCita req) {
        LocalDateTime fh = req.fechaHora().withSecond(0).withNano(0);
        LocalTime h = fh.toLocalTime();
        if (h.isBefore(APERTURA) || h.isAfter(CIERRE) || fh.getDayOfWeek().getValue() == 7 || fh.getMinute() % 30 != 0)
            throw error(HttpStatus.BAD_REQUEST, "La toma de muestras es de lunes a sábado, de 7:00 a 11:00, cada 30 minutos");
        if (fh.isBefore(LocalDateTime.now().plusHours(1)))
            throw error(HttpStatus.BAD_REQUEST, "Reserva con al menos una hora de anticipación");
        if (fh.toLocalDate().isAfter(LocalDate.now().plusDays(MAX_DIAS)))
            throw error(HttpStatus.BAD_REQUEST, "Solo se puede reservar hasta " + MAX_DIAS + " días adelante");

        List<Long> ids = new ArrayList<>(new LinkedHashSet<>(req.analisisIds()));
        List<Analisis> elegidos = analisis.findAllById(ids).stream().filter(Analisis::isActivo).toList();
        if (elegidos.size() != ids.size()) throw error(HttpStatus.BAD_REQUEST, "Algún análisis elegido ya no está disponible");
        List<String> conOrden = elegidos.stream().filter(Analisis::isRequiereOrden).map(Analisis::getNombre).toList();
        if (!conOrden.isEmpty() && !req.tieneOrden())
            throw error(HttpStatus.BAD_REQUEST, "Estos análisis requieren orden médica: " + String.join(", ", conOrden) + ". Confirma que la tienes.");

        String direccion = req.direccion() == null ? null : req.direccion().trim();
        if (req.modalidad() == Modalidad.DOMICILIO && (direccion == null || direccion.length() < 8))
            throw error(HttpStatus.BAD_REQUEST, "Escribe la dirección completa para la toma a domicilio");
        if (req.modalidad() == Modalidad.SEDE) direccion = null;

        // Bloqueo por horario: dos personas no pueden tomar el último cupo a la vez
        citas.bloquear(fh.toLocalDate().toEpochDay() * 10_000 + h.getHour() * 100L + h.getMinute());
        if (citas.countByFechaHoraAndModalidadAndEstadoNot(fh, req.modalidad(), EstadoCita.CANCELADA) >= CUPOS.get(req.modalidad()))
            throw error(HttpStatus.CONFLICT, "Ese horario se acaba de llenar, elige otro");
        if (citas.existsByPacienteAndFechaHoraAndEstadoNot(paciente, fh, EstadoCita.CANCELADA))
            throw error(HttpStatus.CONFLICT, "Ya tienes una cita a esa hora");
        if (citas.countByPacienteAndEstadoAndFechaHoraAfter(paciente, EstadoCita.PENDIENTE, LocalDateTime.now()) >= MAX_PENDIENTES)
            throw error(HttpStatus.CONFLICT, "Ya tienes " + MAX_PENDIENTES + " citas pendientes. Cancela alguna o espera a ser atendido.");

        BigDecimal total = elegidos.stream().map(Analisis::getPrecio).reduce(BigDecimal.ZERO, BigDecimal::add);
        if (req.modalidad() == Modalidad.DOMICILIO) total = total.add(RECARGO_DOMICILIO);

        Cita c = new Cita();
        c.setPaciente(paciente);
        c.setFechaHora(fh);
        c.setModalidad(req.modalidad());
        c.setDireccion(direccion);
        c.setTieneOrden(req.tieneOrden());
        c.setMedicoSolicitante(req.medicoSolicitante() == null || req.medicoSolicitante().isBlank() ? null : req.medicoSolicitante().trim());
        c.setTotal(total);
        c.setAnalisis(new LinkedHashSet<>(elegidos));
        c.setCodigo(nuevoCodigo(fh.toLocalDate()));
        c.registrar(EstadoCita.PENDIENTE, paciente, "Cita reservada en línea");
        citas.save(c);

        Pago p = new Pago();
        p.setCita(c);
        p.setMetodo(req.metodoPago());
        p.setMonto(total);
        pagos.save(p);
        c.setPago(p);

        auditoria.registrar(paciente, "CITA_RESERVADA", c.getCodigo() + " · " + fh + " · " + req.modalidad() + " · S/ " + total);
        avisarReserva(c);
        return CitaDto.of(c);
    }

    private void avisarReserva(Cita c) {
        Usuario p = c.getPaciente();
        int ayuno = c.getAnalisis().stream().mapToInt(Analisis::getAyunoHoras).max().orElse(0);
        List<String> ps = new ArrayList<>();
        ps.add("Tu cita " + c.getCodigo() + " quedó reservada para el " + c.getFechaHora().format(FECHA_LARGA) + ", "
                + (c.getModalidad() == Modalidad.SEDE ? "en nuestra sede principal." : "a domicilio en: " + c.getDireccion() + "."));
        ps.add("Análisis: " + c.getAnalisis().stream().map(Analisis::getNombre).collect(Collectors.joining(", ")) + ". Total: S/ " + c.getTotal() + ".");
        ps.add(ayuno > 0 ? "Importante: ven con " + ayuno + " horas de ayuno (puedes tomar agua)." : "Estos análisis no requieren ayuno.");
        if (c.isTieneOrden()) ps.add("Recuerda traer tu orden médica.");
        ps.add(c.getPago().getMetodo() == Pago.Metodo.YAPE
                ? "Elegiste pagar con Yape: desde tu cuenta registra el número de operación para que confirmemos tu pago."
                : "Pagarás en la sede (o al personal que visite tu domicilio) antes de la toma de muestra.");
        correo.enviar(p.getEmail(), "Cita reservada " + c.getCodigo(), "Tu cita está reservada", "Hola, " + p.getNombres() + ":",
                ps.toArray(String[]::new), "Ver mi cita", correo.url("/paciente"), "Lleva tu DNI. Si no puedes asistir, cancela la cita desde tu cuenta.");
    }

    @Transactional(readOnly = true)
    public List<CitaDto> delPaciente(Usuario paciente) {
        return citas.findByPacienteOrderByFechaHoraDesc(paciente).stream().map(CitaDto::of).toList();
    }

    @Transactional(readOnly = true)
    public CitaDto detalleDelPaciente(Usuario paciente, Long id) {
        Cita c = citas.findWithEventosById(id).filter(x -> x.getPaciente().getId().equals(paciente.getId()))
                .orElseThrow(() -> error(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        return CitaDto.of(c, true);
    }

    @Transactional
    public CitaDto cancelar(Usuario paciente, Long id) {
        Cita c = citas.findById(id).filter(x -> x.getPaciente().getId().equals(paciente.getId()))
                .orElseThrow(() -> error(HttpStatus.NOT_FOUND, "Cita no encontrada"));
        if (c.getEstado() != EstadoCita.PENDIENTE)
            throw error(HttpStatus.CONFLICT, "Solo se pueden cancelar citas que aún no fueron atendidas");
        boolean pagada = c.getPago() != null && c.getPago().getEstado() == Pago.Estado.CONFIRMADO;
        c.registrar(EstadoCita.CANCELADA, paciente, "Cancelada por el paciente" + (pagada ? " (pago confirmado: coordinar devolución)" : ""));
        auditoria.registrar(paciente, "CITA_CANCELADA", c.getCodigo());
        return CitaDto.of(c);
    }

    /** Horas sin cupo en un día (para tacharlas al reservar). */
    @Transactional(readOnly = true)
    public List<String> ocupados(LocalDate dia, Modalidad modalidad) {
        Map<LocalTime, Long> porHora = citas.findByFechaHoraBetweenAndModalidadAndEstadoNot(dia.atStartOfDay(), dia.plusDays(1).atStartOfDay(), modalidad, EstadoCita.CANCELADA)
                .stream().collect(Collectors.groupingBy(c -> c.getFechaHora().toLocalTime(), Collectors.counting()));
        List<String> r = new ArrayList<>();
        porHora.forEach((h, n) -> { if (n >= CUPOS.get(modalidad)) r.add(h.format(DateTimeFormatter.ofPattern("H:mm"))); });
        // Hoy: las horas que ya pasaron (o en menos de 1 hora) tampoco se pueden reservar
        if (dia.equals(LocalDate.now())) {
            for (LocalTime t = APERTURA; !t.isAfter(CIERRE); t = t.plusMinutes(30))
                if (dia.atTime(t).isBefore(LocalDateTime.now().plusHours(1))) r.add(t.format(DateTimeFormatter.ofPattern("H:mm")));
        }
        return r.stream().distinct().sorted(Comparator.comparing(s -> LocalTime.parse(s, DateTimeFormatter.ofPattern("H:mm")))).toList();
    }

    // ===================== Personal del laboratorio =====================

    @Transactional(readOnly = true)
    public List<CitaDto> delDia(LocalDate dia) {
        return citas.findByFechaHoraBetweenOrderByFechaHoraAsc(dia.atStartOfDay(), dia.plusDays(1).atStartOfDay())
                .stream().map(CitaDto::of).toList();
    }

    @Transactional(readOnly = true)
    public List<CitaDto> porEstados(Collection<EstadoCita> estados) {
        return citas.findByEstadoInOrderByFechaHoraAsc(estados).stream().map(CitaDto::of).toList();
    }

    @Transactional(readOnly = true)
    public CitaDto detalle(Long id) {
        return CitaDto.of(buscarConEventos(id), true);
    }

    Cita buscarConEventos(Long id) {
        return citas.findWithEventosById(id).orElseThrow(() -> error(HttpStatus.NOT_FOUND, "Cita no encontrada"));
    }

    /** Transiciones manuales permitidas. EN_VALIDACION y PUBLICADA se alcanzan cargando y validando el resultado. */
    @Transactional
    public CitaDto cambiarEstado(Long id, CambioEstado req, Usuario quien) {
        Cita c = buscarConEventos(id);
        EstadoCita de = c.getEstado(), a = req.estado();
        String nota = req.nota() == null || req.nota().isBlank() ? null : req.nota().trim();
        boolean ok = (de == EstadoCita.PENDIENTE && (a == EstadoCita.RECIBIDA || a == EstadoCita.CANCELADA))
                || (de == EstadoCita.RECIBIDA && a == EstadoCita.EN_ANALISIS);
        if (!ok) throw error(HttpStatus.CONFLICT, "No se puede pasar de «" + de.etiqueta + "» a «" + a.etiqueta + "»");
        if (a == EstadoCita.CANCELADA && nota == null) throw error(HttpStatus.BAD_REQUEST, "Indica el motivo de la cancelación");

        if (a == EstadoCita.RECIBIDA) {
            Pago p = c.getPago();
            if (p.getEstado() != Pago.Estado.CONFIRMADO) {
                if (!req.cobroEnSede())
                    throw error(HttpStatus.CONFLICT, "El pago no está confirmado. Confirma el Yape o registra el cobro en sede.");
                p.setMetodo(Pago.Metodo.SEDE);
                p.setEstado(Pago.Estado.CONFIRMADO);
                p.setRevisadoPor(quien.getNombreFirma());
                p.setRevisadoEn(LocalDateTime.now());
                auditoria.registrar(quien, "PAGO_COBRADO_SEDE", c.getCodigo() + " · S/ " + p.getMonto());
            }
            c.setCodigoMuestra(nuevoCodigoMuestra(LocalDate.now()));
            nota = (nota == null ? "" : nota + " · ") + "Código de muestra " + c.getCodigoMuestra();
        }
        c.registrar(a, quien, nota);
        auditoria.registrar(quien, "ESTADO_CAMBIADO", c.getCodigo() + ": " + de + " → " + a + (nota == null ? "" : " (" + nota + ")"));
        if (a == EstadoCita.CANCELADA) {
            Usuario p = c.getPaciente();
            correo.enviar(p.getEmail(), "Cita " + c.getCodigo() + " cancelada", "Tu cita fue cancelada", "Hola, " + p.getNombres() + ":",
                    new String[]{"El laboratorio canceló tu cita " + c.getCodigo() + " del " + c.getFechaHora().format(FECHA_LARGA) + ".", "Motivo: " + req.nota().trim()},
                    "Reservar otra fecha", correo.url("/cita"), "Si tenías un pago confirmado, nos comunicaremos contigo para la devolución.");
        }
        return CitaDto.of(c, true);
    }

    /** RF-06: el laboratorio asigna explícitamente qué médico puede ver el caso. */
    @Transactional
    public CitaDto asignarMedico(Long id, Long medicoId, Usuario quien) {
        Cita c = buscarConEventos(id);
        if (c.getEstado() == EstadoCita.CANCELADA) throw error(HttpStatus.CONFLICT, "La cita está cancelada");
        Usuario m = null;
        if (medicoId != null) {
            m = usuarios.findById(medicoId).filter(u -> u.getRol() == Rol.MEDICO && u.isActivo())
                    .orElseThrow(() -> error(HttpStatus.BAD_REQUEST, "Médico no válido"));
        }
        Usuario antes = c.getMedico();
        if (Objects.equals(antes == null ? null : antes.getId(), medicoId)) return CitaDto.of(c, true);
        c.setMedico(m);
        auditoria.registrar(quien, "MEDICO_ASIGNADO", c.getCodigo() + ": " + (antes == null ? "ninguno" : antes.getNombreFirma())
                + " → " + (m == null ? "ninguno" : m.getNombreFirma() + " (CMP " + m.getCmp() + ")"));
        if (m != null) {
            correo.enviar(m.getEmail(), "Nuevo caso asignado", "Se te asignó un caso", "Hola, " + m.getNombreFirma() + ":",
                    new String[]{"El laboratorio te asignó la orden " + c.getCodigo() + ".",
                            c.getEstado() == EstadoCita.PUBLICADA ? "El resultado ya está publicado y puedes revisarlo en el portal."
                                    : "Te avisaremos por correo cuando el resultado esté validado."},
                    "Abrir mis casos", correo.url("/medico"), "Por confidencialidad, este correo no incluye datos clínicos.");
        }
        return CitaDto.of(c, true);
    }

    @Transactional(readOnly = true)
    public ResumenDto resumen(LocalDate dia) {
        List<Cita> hoy = citas.findByFechaHoraBetweenOrderByFechaHoraAsc(dia.atStartOfDay(), dia.plusDays(1).atStartOfDay())
                .stream().filter(c -> c.getEstado() != EstadoCita.CANCELADA).toList();
        List<Cita> rango = citas.findByFechaHoraBetweenOrderByFechaHoraAsc(dia.minusDays(6).atStartOfDay(), dia.plusDays(1).atStartOfDay());
        List<DiaDto> semana = new ArrayList<>();
        for (int i = 6; i >= 0; i--) {
            LocalDate d = dia.minusDays(i);
            semana.add(new DiaDto(d, rango.stream().filter(c -> c.getEstado() != EstadoCita.CANCELADA && c.getFechaHora().toLocalDate().equals(d)).count()));
        }
        long porValidar = citas.findByEstadoInOrderByFechaHoraAsc(List.of(EstadoCita.EN_VALIDACION)).size();
        long porConfirmar = pagos.findByEstadoInOrderByReportadoEnAsc(List.of(Pago.Estado.POR_CONFIRMAR)).size();
        return new ResumenDto(hoy.size(),
                hoy.stream().filter(c -> c.getEstado() == EstadoCita.PENDIENTE).count(),
                hoy.stream().filter(c -> c.getEstado() == EstadoCita.RECIBIDA || c.getEstado() == EstadoCita.EN_ANALISIS).count(),
                porValidar, porConfirmar,
                hoy.stream().filter(c -> c.getEstado() == EstadoCita.PUBLICADA).count(),
                hoy.stream().filter(c -> c.getModalidad() == Modalidad.DOMICILIO).count(),
                hoy.stream().filter(c -> c.getPago() != null && c.getPago().getEstado() == Pago.Estado.CONFIRMADO)
                        .map(Cita::getTotal).reduce(BigDecimal.ZERO, BigDecimal::add),
                semana);
    }

    // ===================== Códigos =====================

    /** Orden legible: VN-AAMM-#### */
    public String nuevoCodigo(LocalDate fecha) {
        String prefijo = "VN-" + fecha.format(DateTimeFormatter.ofPattern("yyMM")) + "-";
        citas.bloquear(prefijo.hashCode());
        return prefijo + String.format("%04d", citas.countByCodigoStartingWith(prefijo) + 1);
    }

    /** Código único de muestra (RF-04.7): M-AAMMDD-XXXX, impreso en la etiqueta del tubo. */
    public String nuevoCodigoMuestra(LocalDate fecha) {
        String abc = "ACDEFGHJKMNPQRTUVWXY3479";
        String c;
        do {
            StringBuilder sb = new StringBuilder("M-").append(fecha.format(DateTimeFormatter.ofPattern("yyMMdd"))).append('-');
            for (int i = 0; i < 4; i++) sb.append(abc.charAt(RANDOM.nextInt(abc.length())));
            c = sb.toString();
        } while (citas.existsByCodigoMuestra(c));
        return c;
    }

    static ResponseStatusException error(HttpStatus s, String m) {
        return new ResponseStatusException(s, m);
    }
}
