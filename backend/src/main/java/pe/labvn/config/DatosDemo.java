package pe.labvn.config;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.core.annotation.Order;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;
import pe.labvn.analisis.Analisis;
import pe.labvn.analisis.AnalisisRepository;
import pe.labvn.cita.*;
import pe.labvn.pago.Pago;
import pe.labvn.pago.PagoRepository;
import pe.labvn.resultado.Resultado;
import pe.labvn.resultado.ResultadoItem;
import pe.labvn.resultado.ResultadoRepository;
import pe.labvn.usuario.Rol;
import pe.labvn.usuario.Usuario;
import pe.labvn.usuario.UsuarioRepository;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.Arrays;
import java.util.LinkedHashSet;

/**
 * Datos de demostración (DEMO_DATA=true) la primera vez que la base no tiene pacientes.
 * Correos con dominio example.com (reservado, nunca llega a nadie real).
 */
@Slf4j
@Order(2)
@Component
@RequiredArgsConstructor
@ConditionalOnProperty(name = "app.demo-data", havingValue = "true")
public class DatosDemo implements ApplicationRunner {

    private final UsuarioRepository usuarios;
    private final AnalisisRepository analisis;
    private final CitaRepository citas;
    private final PagoRepository pagos;
    private final ResultadoRepository resultados;
    private final CitaService citaService;
    private final PasswordEncoder encoder;

    private Usuario miguel, carmen;

    @Override
    @Transactional
    public void run(ApplicationArguments args) {
        if (usuarios.countByRol(Rol.PACIENTE) > 0) return;
        log.info("Base sin pacientes: cargando datos de demostración");

        String pac = encoder.encode("Paciente2026");
        Usuario rosa = paciente("rosa.quispe", "Rosa", "Quispe Mamani", "74851236", "951204880", "1979-03-14", "F", pac);
        Usuario juan = paciente("juan.mamani", "Juan", "Mamani Ccori", "41827730", "951330122", "1968-07-02", "M", pac);
        Usuario elena = paciente("elena.apaza", "Elena", "Apaza Flores", "70219945", "952118044", "1990-11-21", "F", pac);
        Usuario lucia = paciente("lucia.choque", "Lucía", "Choque Vilca", "72664018", "953870211", "1985-05-09", "F", pac);
        Usuario pedro = paciente("pedro.huanca", "Pedro", "Huanca Rojas", "45501234", "950662310", "1958-01-30", "M", pac);
        Usuario ana = paciente("ana.pari", "Ana", "Pari Condori", "47719020", "954201778", "1996-09-17", "F", pac);
        Usuario carlos = paciente("carlos.yupanqui", "Carlos", "Yupanqui Torres", "46628811", "951009563", "1972-12-05", "M", pac);

        String med = encoder.encode("Medico2026");
        Usuario luis = medico("luis.condori", "Luis Alberto", "Condori Apaza", "40112233", "045812", "024517", "Medicina Interna", "M", med);
        Usuario patricia = medico("patricia.vargas", "Patricia", "Vargas Ramos", "40998877", "052233", "031090", "Endocrinología", "F", med);

        String per = encoder.encode("Personal2026");
        carmen = personal("carmen.huanca", "Carmen Rosa", "Huanca Lipa", "42335566", "Tecnóloga médica · Jefa de laboratorio", "CTMP 08431", "F", per);
        miguel = personal("miguel.ccama", "Miguel", "Ccama Quispe", "43887722", "Técnico de laboratorio", null, "M", per);

        LocalDate hoy = LocalDate.now();

        // Historial de Rosa (gráfico de evolución)
        int[] dias = {150, 105, 60};
        String[] hb = {"14.2", "14.6", "14.9"}, glu = {"92", "97", "101"};
        for (int k = 0; k < dias.length; k++) {
            Cita h = cita(rosa, luis, hoy.minusDays(dias[k]).atTime(7, 30), Modalidad.SEDE, EstadoCita.PUBLICADA, Pago.Metodo.SEDE, "HEMO", "GLU");
            resultado(h, hoy.minusDays(dias[k] - 1).atTime(11, 0),
                    new ResultadoItem("Hemoglobina", hb[k], "g/dL", "12.0", "17.5"),
                    new ResultadoItem("Glucosa en ayunas", glu[k], "mg/dL", "70", "100"));
        }

        Cita c1 = cita(rosa, luis, hoy.minusDays(6).atTime(7, 30), Modalidad.SEDE, EstadoCita.PUBLICADA, Pago.Metodo.YAPE, "HEMO", "GLU");
        resultado(c1, hoy.minusDays(5).atTime(10, 42),
                new ResultadoItem("Hemoglobina", "15.1", "g/dL", "12.0", "17.5"),
                new ResultadoItem("Hematocrito", "45.2", "%", "36", "52"),
                new ResultadoItem("Leucocitos", "11.8", "×10³/µL", "4.5", "11.0"),
                new ResultadoItem("Neutrófilos", "72", "%", "40", "70"),
                new ResultadoItem("Linfocitos", "22", "%", "20", "40"),
                new ResultadoItem("Plaquetas", "248", "×10³/µL", "150", "450"),
                new ResultadoItem("Glucosa en ayunas", "104", "mg/dL", "70", "100"));
        Cita c2 = cita(rosa, null, hoy.minusDays(19).atTime(8, 0), Modalidad.SEDE, EstadoCita.PUBLICADA, Pago.Metodo.SEDE, "ORI");
        resultado(c2, hoy.minusDays(19).atTime(15, 10),
                new ResultadoItem("pH", "6.0", "-", "5.0", "8.0"),
                new ResultadoItem("Densidad", "1.020", "-", "1.005", "1.030"),
                new ResultadoItem("Leucocitos (sedimento)", "2", "por campo", "0", "5"),
                new ResultadoItem("Hematíes (sedimento)", "1", "por campo", "0", "3"));
        Cita c3 = cita(juan, patricia, hoy.minusDays(6).atTime(7, 0), Modalidad.SEDE, EstadoCita.PUBLICADA, Pago.Metodo.SEDE, "LIP");
        resultado(c3, hoy.minusDays(5).atTime(11, 5),
                new ResultadoItem("Colesterol total", "232", "mg/dL", null, "200"),
                new ResultadoItem("Triglicéridos", "185", "mg/dL", null, "150"),
                new ResultadoItem("HDL", "48", "mg/dL", "40", null),
                new ResultadoItem("LDL", "127", "mg/dL", null, "130"));
        Cita c4 = cita(elena, patricia, hoy.minusDays(7).atTime(9, 0), Modalidad.SEDE, EstadoCita.PUBLICADA, Pago.Metodo.YAPE, "TIR");
        c4.setTieneOrden(true);
        resultado(c4, hoy.minusDays(5).atTime(9, 30),
                new ResultadoItem("TSH", "2.1", "µUI/mL", "0.4", "4.0"),
                new ResultadoItem("T4 libre", "1.2", "ng/dL", "0.8", "1.8"));
        Cita c5 = cita(lucia, luis, hoy.minusDays(8).atTime(8, 30), Modalidad.DOMICILIO, EstadoCita.PUBLICADA, Pago.Metodo.SEDE, "HBA");
        resultado(c5, hoy.minusDays(7).atTime(12, 0), new ResultadoItem("Hemoglobina glicosilada", "6.1", "%", "4.0", "5.6"));

        // Próxima cita de Rosa: eligió Yape y aún no reporta el pago
        LocalDate prox = siguienteHabil(hoy.plusDays(6));
        cita(rosa, null, prox.atTime(8, 30), Modalidad.SEDE, EstadoCita.PENDIENTE, Pago.Metodo.YAPE, "LIP", "GLU");

        // Actividad de los últimos días (gráfico semanal del personal)
        Usuario[] rot = {juan, elena, lucia, pedro, ana, carlos};
        int[] porDia = {4, 6, 3, 5, 7, 2};
        for (int d = 1; d <= porDia.length; d++) {
            LocalDate dia = hoy.minusDays(d);
            if (dia.getDayOfWeek().getValue() == 7) continue;
            for (int k = 0; k < porDia[d - 1]; k++) {
                Cita h = cita(rot[(d + k) % rot.length], null, dia.atTime(7 + k / 2, (k % 2) * 30), Modalidad.SEDE, EstadoCita.PUBLICADA, Pago.Metodo.SEDE, "PCR");
                resultado(h, dia.atTime(13, 0), new ResultadoItem("Proteína C reactiva", String.valueOf(1 + (d + k) % 4), "mg/L", null, "5"));
            }
        }

        // Agenda de hoy en distintos estados
        LocalDate ag = hoy.getDayOfWeek().getValue() == 7 ? hoy.plusDays(1) : hoy;
        cita(juan, null, ag.atTime(7, 0), Modalidad.SEDE, EstadoCita.RECIBIDA, Pago.Metodo.SEDE, "PCR");
        cita(lucia, luis, ag.atTime(7, 30), Modalidad.SEDE, EstadoCita.EN_ANALISIS, Pago.Metodo.YAPE, "HBA", "GLU");
        Cita v = cita(pedro, luis, ag.atTime(8, 0), Modalidad.SEDE, EstadoCita.EN_VALIDACION, Pago.Metodo.SEDE, "HEMO");
        borrador(v, new ResultadoItem("Hemoglobina", "11.4", "g/dL", "12.0", "17.5"),
                new ResultadoItem("Hematocrito", "35.1", "%", "36", "52"),
                new ResultadoItem("Leucocitos", "7.2", "×10³/µL", "4.5", "11.0"),
                new ResultadoItem("Neutrófilos", "58", "%", "40", "70"),
                new ResultadoItem("Linfocitos", "33", "%", "20", "40"),
                new ResultadoItem("Plaquetas", "265", "×10³/µL", "150", "450"));
        Cita y = cita(ana, null, ag.atTime(9, 30), Modalidad.SEDE, EstadoCita.PENDIENTE, Pago.Metodo.YAPE, "ORI", "HCG");
        Pago py = y.getPago();
        py.setEstado(Pago.Estado.POR_CONFIRMAR);
        py.setOperacion("10458821");
        py.setCelularPagador(ana.getCelular());
        py.setReportadoEn(LocalDateTime.now().minusHours(2));
        cita(carlos, null, ag.atTime(10, 0), Modalidad.DOMICILIO, EstadoCita.PENDIENTE, Pago.Metodo.SEDE, "TIR").setTieneOrden(true);
        cita(elena, null, ag.atTime(10, 30), Modalidad.SEDE, EstadoCita.PENDIENTE, Pago.Metodo.SEDE, "GLU", "LIP");
    }

    private static LocalDate siguienteHabil(LocalDate d) {
        return d.getDayOfWeek().getValue() == 7 ? d.plusDays(1) : d;
    }

    private Usuario base(String correo, String nombres, String apellidos, String dni, String sexo, Rol rol, String hash) {
        Usuario u = new Usuario();
        u.setEmail(correo + "@example.com");
        u.setNombres(nombres);
        u.setApellidos(apellidos);
        u.setDni(dni);
        u.setSexo(sexo);
        u.setRol(rol);
        u.setPassword(hash);
        u.setEmailVerificado(true);
        u.setCreadoEn(LocalDateTime.now().minusDays(200));
        return u;
    }

    private Usuario paciente(String correo, String n, String a, String dni, String cel, String nac, String sexo, String hash) {
        Usuario u = base(correo, n, a, dni, sexo, Rol.PACIENTE, hash);
        u.setCelular(cel);
        u.setFechaNacimiento(LocalDate.parse(nac));
        u.setAceptoTerminosEn(u.getCreadoEn());
        return usuarios.save(u);
    }

    private Usuario medico(String correo, String n, String a, String dni, String cmp, String rne, String esp, String sexo, String hash) {
        Usuario u = base(correo, n, a, dni, sexo, Rol.MEDICO, hash);
        u.setCmp(cmp);
        u.setRne(rne);
        u.setEspecialidad(esp);
        return usuarios.save(u);
    }

    private Usuario personal(String correo, String n, String a, String dni, String cargo, String coleg, String sexo, String hash) {
        Usuario u = base(correo, n, a, dni, sexo, Rol.PERSONAL, hash);
        u.setCargo(cargo);
        u.setColegiatura(coleg);
        return usuarios.save(u);
    }

    /** Crea la cita y su historial de estados hasta el estado pedido, como si hubiera pasado por el flujo real. */
    private Cita cita(Usuario p, Usuario m, LocalDateTime fh, Modalidad mod, EstadoCita est, Pago.Metodo metodo, String... codigos) {
        Cita c = new Cita();
        c.setPaciente(p);
        c.setMedico(m);
        c.setFechaHora(fh);
        c.setModalidad(mod);
        if (mod == Modalidad.DOMICILIO) c.setDireccion("Jr. Los Incas 318, Barrio Bellavista");
        var lista = Arrays.stream(codigos).map(cod -> analisis.findByCodigo(cod).orElseThrow()).toList();
        c.setAnalisis(new LinkedHashSet<>(lista));
        BigDecimal total = lista.stream().map(Analisis::getPrecio).reduce(BigDecimal.ZERO, BigDecimal::add);
        c.setTotal(mod == Modalidad.DOMICILIO ? total.add(CitaService.RECARGO_DOMICILIO) : total);
        c.setCodigo(citaService.nuevoCodigo(fh.toLocalDate()));
        c.setCreadaEn(fh.minusDays(2));

        evento(c, EstadoCita.PENDIENTE, p, "Cita reservada en línea", fh.minusDays(2));
        if (est.ordinal() >= EstadoCita.RECIBIDA.ordinal() && est != EstadoCita.CANCELADA) {
            c.setCodigoMuestra(citaService.nuevoCodigoMuestra(fh.toLocalDate()));
            evento(c, EstadoCita.RECIBIDA, miguel, "Código de muestra " + c.getCodigoMuestra(), fh.plusMinutes(5));
        }
        if (est.ordinal() >= EstadoCita.EN_ANALISIS.ordinal() && est != EstadoCita.CANCELADA)
            evento(c, EstadoCita.EN_ANALISIS, miguel, null, fh.plusMinutes(40));
        if (est.ordinal() >= EstadoCita.EN_VALIDACION.ordinal() && est != EstadoCita.CANCELADA)
            evento(c, EstadoCita.EN_VALIDACION, miguel, "Resultados registrados, pendientes de validación", fh.plusHours(2));
        c.setEstado(est);
        citas.save(c);

        Pago pg = new Pago();
        pg.setCita(c);
        pg.setMetodo(metodo);
        pg.setMonto(c.getTotal());
        boolean cobrado = est != EstadoCita.PENDIENTE;
        pg.setEstado(cobrado ? Pago.Estado.CONFIRMADO : Pago.Estado.PENDIENTE);
        if (cobrado) {
            pg.setRevisadoPor(miguel.getNombreFirma());
            pg.setRevisadoEn(fh);
            if (metodo == Pago.Metodo.YAPE) {
                pg.setOperacion(String.valueOf(10_000_000 + Math.abs(c.getCodigo().hashCode() % 89_999_999)));
                pg.setCelularPagador(p.getCelular());
                pg.setReportadoEn(fh.minusDays(1));
            }
        }
        pagos.save(pg);
        c.setPago(pg);
        return c;
    }

    private void evento(Cita c, EstadoCita e, Usuario u, String nota, LocalDateTime cuando) {
        c.registrar(e, u, nota);
        c.getEventos().get(c.getEventos().size() - 1).setFecha(cuando);
    }

    private Resultado nuevoResultado(Cita c, LocalDateTime cuando, ResultadoItem... items) {
        Resultado r = new Resultado();
        r.setCita(c);
        r.setRegistradoPorId(miguel.getId());
        r.setRegistradoPor(miguel.getNombreFirma());
        r.setRegistradoEn(cuando.minusHours(1));
        for (ResultadoItem i : items) r.agregar(i);
        return r;
    }

    private void borrador(Cita c, ResultadoItem... items) {
        resultados.save(nuevoResultado(c, c.getFechaHora().plusHours(3), items));
    }

    private void resultado(Cita c, LocalDateTime cuando, ResultadoItem... items) {
        Resultado r = resultados.saveAndFlush(nuevoResultado(c, cuando, items));   // primero se registra…
        r.setValidadoPorId(carmen.getId());
        r.setValidadoPor(carmen.getNombreFirma());
        r.setValidadoCargo(carmen.getCargo() + " · " + carmen.getColegiatura());
        r.setValidadoEn(cuando);
        r.setCodigoVerificacion(("D" + Integer.toString(Math.abs(c.getCodigo().hashCode()), 36).toUpperCase() + "AAAAAAAAAA").substring(0, 10));
        resultados.saveAndFlush(r);                                                // …y luego se valida
        // Historial completo hasta la publicación
        if (c.getEventos().stream().noneMatch(e -> e.getEstado() == EstadoCita.EN_VALIDACION)) {
            c.setEstado(EstadoCita.PUBLICADA);
        }
        evento(c, EstadoCita.PUBLICADA, carmen, "Resultado validado y publicado", cuando);
        citas.flush();
    }
}
