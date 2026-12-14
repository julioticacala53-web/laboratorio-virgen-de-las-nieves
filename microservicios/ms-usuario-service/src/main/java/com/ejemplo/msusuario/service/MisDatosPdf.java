package com.ejemplo.msusuario.service;

import com.ejemplo.msusuario.dto.Actividad;
import com.ejemplo.msusuario.entity.Rol;
import com.ejemplo.msusuario.entity.Usuario;
import com.lowagie.text.*;
import com.lowagie.text.pdf.*;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Service;

import java.awt.Color;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Map;

/** «Descargar mis datos» (derecho de acceso, Ley 29733) en un PDF legible, con el estilo del informe de resultados. */
@Service
public class MisDatosPdf {

    private static final Color OSCURO = new Color(0x2B, 0x30, 0x35);
    private static final Color ROJO = new Color(0xB8, 0x32, 0x2A);
    private static final Color GRIS = new Color(0x6F, 0x6A, 0x61);
    private static final Color FONDO = new Color(0xF4, 0xF5, 0xF6);
    private static final Color LINEA = new Color(0xDD, 0xE0, 0xE3);
    private static final DateTimeFormatter F = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    private static final DateTimeFormatter FH = DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm");

    private static final Map<String, String> ROLES = Map.of("PACIENTE", "Paciente", "MEDICO", "Médico",
            "PERSONAL", "Personal del laboratorio", "ADMIN", "Administrador");
    private static final Map<String, String> ESTADOS = Map.of("PENDIENTE", "Reservada", "RECIBIDA", "Muestra recibida",
            "EN_ANALISIS", "En análisis", "EN_VALIDACION", "En validación", "PUBLICADA", "Resultado publicado", "CANCELADA", "Cancelada");
    private static final Map<String, String> PAGOS = Map.of("PENDIENTE", "Pendiente", "POR_CONFIRMAR", "Por confirmar",
            "CONFIRMADO", "Confirmado", "OBSERVADO", "Observado", "RECHAZADO", "Observado");
    private static final Map<String, String> METODOS = Map.of("YAPE", "Yape", "PLIN", "Plin", "TRANSFERENCIA", "Transferencia", "SEDE", "En sede");
    private static final Map<String, String> ACCIONES = Map.ofEntries(
            Map.entry("LOGIN_OK", "Ingreso"), Map.entry("LOGIN_FALLIDO", "Intento de ingreso fallido"),
            Map.entry("LOGIN_BLOQUEADO", "Ingreso bloqueado"), Map.entry("CUENTA_BLOQUEADA", "Cuenta bloqueada temporalmente"),
            Map.entry("LOGOUT", "Cierre de sesión"), Map.entry("CLAVE_CAMBIADA", "Cambio de contraseña"),
            Map.entry("CLAVE_RESTABLECIDA", "Contraseña restablecida"), Map.entry("CORREO_VERIFICADO", "Correo confirmado"),
            Map.entry("REGISTRO", "Creación de la cuenta"), Map.entry("CUENTA_ACTIVADA", "Cuenta activada"),
            Map.entry("SESIONES_CERRADAS", "Cierre de las demás sesiones"), Map.entry("DATOS_ACTUALIZADOS", "Actualización de datos"),
            Map.entry("DATOS_EXPORTADOS", "Descarga de datos personales"), Map.entry("RECUPERACION_SOLICITADA", "Recuperación de contraseña"),
            Map.entry("CLAVE_CAMBIO_FALLIDO", "Intento fallido de cambio de contraseña"), Map.entry("RESULTADO_CONSULTADO", "Consulta de un resultado"),
            Map.entry("PDF_DESCARGADO", "Descarga de un informe PDF"), Map.entry("CITA_RESERVADA", "Reserva de una cita"),
            Map.entry("CITA_CANCELADA", "Cancelación de una cita"), Map.entry("PAGO_REPORTADO", "Registro de un pago en línea"),
            Map.entry("HISTORIAL_CONSULTADO", "Consulta de un historial"), Map.entry("RESULTADO_VALIDADO", "Validación de un resultado"),
            Map.entry("RESULTADO_DEVUELTO", "Resultado devuelto a carga"), Map.entry("ESTADO_CAMBIADO", "Cambio de estado de una cita"),
            Map.entry("MEDICO_ASIGNADO", "Asignación de médico"), Map.entry("CORREO_VERIFICADO_MANUAL", "Correo confirmado por el laboratorio"),
            Map.entry("CORREO_CORREGIDO", "Corrección del correo"), Map.entry("USUARIO_CREADO", "Creación de una cuenta"),
            Map.entry("INVITACION_REENVIADA", "Invitación reenviada"), Map.entry("VERIFICACION_REENVIADA", "Correo de confirmación reenviado"),
            Map.entry("ADMIN_INICIAL", "Creación del administrador"), Map.entry("CATALOGO_CREADO", "Análisis agregado al catálogo"),
            Map.entry("CATALOGO_EDITADO", "Análisis editado en el catálogo"));

    private final BaseFont normal;
    private final BaseFont negrita;

    public MisDatosPdf() throws IOException {
        normal = fuente("fonts/LiberationSans-Regular.ttf");
        negrita = fuente("fonts/LiberationSans-Bold.ttf");
    }

    private static BaseFont fuente(String ruta) throws IOException {
        byte[] b = new ClassPathResource(ruta).getContentAsByteArray();
        return BaseFont.createFont(ruta.substring(ruta.lastIndexOf('/') + 1), BaseFont.IDENTITY_H, BaseFont.EMBEDDED, true, b, null);
    }

    private Font f(float t, boolean bold, Color c) {
        return new Font(bold ? negrita : normal, t, Font.NORMAL, c);
    }

    public byte[] generar(Usuario u, List<Map<String, Object>> citas, List<Actividad> actividad) {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        Document doc = new Document(PageSize.A4, 40, 40, 40, 60);
        PdfWriter w = PdfWriter.getInstance(doc, out);
        w.setPageEvent(new Pie());
        doc.addTitle("Mis datos personales — " + u.getNombres() + " " + u.getApellidos());
        doc.addAuthor("Laboratorio Clínico Virgen de las Nieves");
        doc.open();

        // Encabezado
        PdfPTable cab = new PdfPTable(new float[]{3, 2});
        cab.setWidthPercentage(100);
        PdfPCell izq = celda(null, OSCURO, 16);
        izq.addElement(new Paragraph("LABORATORIO CLÍNICO", f(9, true, new Color(0xA9, 0xAE, 0xB3))));
        izq.addElement(new Paragraph("Virgen de las Nieves", f(20, true, Color.WHITE)));
        cab.addCell(izq);
        PdfPCell der = celda(null, OSCURO, 16);
        der.addElement(derecha("MIS DATOS PERSONALES", f(11, true, Color.WHITE)));
        der.addElement(derecha("Generado el " + LocalDateTime.now().format(FH), f(9, false, new Color(0xD3, 0xD6, 0xD9))));
        cab.addCell(der);
        doc.add(cab);

        Paragraph intro = new Paragraph("Este documento reúne toda la información personal que el laboratorio guarda sobre ti, "
                + "en cumplimiento del derecho de acceso de la Ley N.° 29733 de Protección de Datos Personales.", f(9.5f, false, GRIS));
        intro.setSpacingBefore(10);
        doc.add(intro);

        // Datos personales
        doc.add(titulo("Datos personales"));
        PdfPTable datos = new PdfPTable(new float[]{1.3f, 2.2f, 1.3f, 2.2f});
        datos.setWidthPercentage(100);
        par(datos, "Nombres", u.getNombres());
        par(datos, "Apellidos", u.getApellidos());
        par(datos, "DNI", u.getDni());
        par(datos, "Fecha de nacimiento", u.getFechaNacimiento() == null ? null : u.getFechaNacimiento().format(F));
        par(datos, "Sexo", "F".equals(u.getSexo()) ? "Femenino" : "M".equals(u.getSexo()) ? "Masculino" : null);
        par(datos, "Celular", u.getCelular());
        par(datos, "Correo electrónico", u.getEmail());
        par(datos, "Tipo de cuenta", ROLES.getOrDefault(u.getRol().name(), u.getRol().name()));
        if (u.getRol() == Rol.MEDICO) {
            par(datos, "CMP", u.getCmp());
            par(datos, "RNE", u.getRne());
            par(datos, "Especialidad", u.getEspecialidad());
            par(datos, "", "");
        } else if (u.getRol() == Rol.PERSONAL || u.getRol() == Rol.ADMIN) {
            par(datos, "Cargo", u.getCargo());
            par(datos, "Colegiatura", u.getColegiatura());
        }
        doc.add(datos);

        // Cuenta
        doc.add(titulo("Tu cuenta"));
        PdfPTable cuenta = new PdfPTable(new float[]{1.3f, 2.2f, 1.3f, 2.2f});
        cuenta.setWidthPercentage(100);
        par(cuenta, "Creada el", fh(u.getCreadoEn()));
        par(cuenta, "Último ingreso", fh(u.getUltimoAcceso()));
        par(cuenta, "Correo confirmado", u.isEmailVerificado() ? "Sí" : "No");
        par(cuenta, "Estado", u.isActivo() ? "Activa" : "Desactivada");
        par(cuenta, "Aceptó el tratamiento de datos", fh(u.getAceptoTerminosEn()));
        par(cuenta, "Contraseña", "Guardada cifrada (nadie puede verla)");
        doc.add(cuenta);

        // Citas (solo pacientes)
        if (u.getRol() == Rol.PACIENTE) {
            doc.add(titulo("Mis citas y análisis (" + citas.size() + ")"));
            if (citas.isEmpty()) {
                doc.add(new Paragraph("Todavía no tienes citas registradas.", f(10, false, GRIS)));
            } else {
                PdfPTable t = tabla(new float[]{1.5f, 1.4f, 3.4f, 1.6f, 1.9f, 1f}, "Orden", "Fecha", "Análisis", "Estado", "Pago", "Total");
                boolean par = false;
                for (Map<String, Object> c : citas) {
                    Color fondo = par ? FONDO : Color.WHITE; par = !par;
                    t.addCell(celda(new Phrase(txt(c.get("codigo")), f(9, true, OSCURO)), fondo, 6));
                    t.addCell(celda(new Phrase(fecha(c.get("fechaHora")), f(9, false, OSCURO)), fondo, 6));
                    t.addCell(celda(new Phrase(analisis(c.get("analisis")), f(9, false, OSCURO)), fondo, 6));
                    String est = txt(c.get("estado"));
                    t.addCell(celda(new Phrase(ESTADOS.getOrDefault(est, est), f(9, false, "CANCELADA".equals(est) ? GRIS : OSCURO)), fondo, 6));
                    t.addCell(celda(new Phrase(pago(c.get("pago")), f(9, false, OSCURO)), fondo, 6));
                    t.addCell(celda(new Phrase(soles(c.get("total")), f(9, false, OSCURO)), fondo, 6));
                }
                doc.add(t);
                doc.add(new Paragraph("Los informes de resultados se descargan en PDF desde tu panel (botón «Ver resultado»).", f(8.5f, false, GRIS)));
            }
        }

        // Actividad
        doc.add(titulo("Actividad reciente de tu cuenta"));
        if (actividad == null || actividad.isEmpty()) {
            doc.add(new Paragraph("Sin actividad registrada.", f(10, false, GRIS)));
        } else {
            PdfPTable t = tabla(new float[]{1.6f, 3f, 1.6f}, "Fecha", "Acción", "Dirección IP");
            boolean par = false;
            for (Actividad a : actividad) {
                Color fondo = par ? FONDO : Color.WHITE; par = !par;
                t.addCell(celda(new Phrase(fh(a.fecha()), f(9, false, OSCURO)), fondo, 5));
                t.addCell(celda(new Phrase(ACCIONES.getOrDefault(a.accion(), a.accion()), f(9, false, OSCURO)), fondo, 5));
                t.addCell(celda(new Phrase(a.ip() == null ? "—" : a.ip(), f(9, false, GRIS)), fondo, 5));
            }
            doc.add(t);
        }

        // Derechos (si queda poco espacio, empiezan en una página nueva para no dejar el título solo)
        if (w.getVerticalPosition(true) < 170) doc.newPage();
        doc.add(titulo("Tus derechos"));
        for (String s : new String[]{
                "Acceso: puedes descargar este documento cuando quieras desde «Mi cuenta».",
                "Rectificación: tu celular lo cambias tú en «Mi cuenta»; para corregir nombre, DNI o fecha de nacimiento acércate a la sede con tu DNI.",
                "Cancelación y oposición: solicítalo en la sede o al (051) 32 1450.",
                "Conservación: los resultados validados se guardan según la NTS N.° 139-MINSA/2018/DGAIN aunque dejes de usar el portal."}) {
            Paragraph p = new Paragraph("•  " + s, f(9.5f, false, OSCURO));
            p.setSpacingAfter(3);
            doc.add(p);
        }
        doc.close();
        return out.toByteArray();
    }

    // ---------------------------------------------------------------- ayudas
    private Paragraph derecha(String s, Font fu) {
        Paragraph p = new Paragraph(s, fu);
        p.setAlignment(Element.ALIGN_RIGHT);
        return p;
    }

    private Paragraph titulo(String s) {
        Paragraph p = new Paragraph(s, f(12.5f, true, OSCURO));
        p.setSpacingBefore(16);
        p.setSpacingAfter(6);
        return p;
    }

    private PdfPTable tabla(float[] anchos, String... cab) {
        PdfPTable t = new PdfPTable(anchos);
        t.setWidthPercentage(100);
        t.setHeaderRows(1);
        for (String h : cab) t.addCell(celda(new Phrase(h, f(9, true, Color.WHITE)), OSCURO, 6));
        return t;
    }

    private void par(PdfPTable t, String k, String v) {
        PdfPCell a = celda(new Phrase(k, f(8.5f, false, GRIS)), Color.WHITE, 6);
        a.setBorderColorBottom(LINEA); a.setBorderWidthBottom(0.6f);
        PdfPCell b = celda(new Phrase(v == null || v.isBlank() ? (k.isEmpty() ? "" : "—") : v, f(10, true, OSCURO)), Color.WHITE, 6);
        b.setBorderColorBottom(LINEA); b.setBorderWidthBottom(0.6f);
        t.addCell(a); t.addCell(b);
    }

    private static PdfPCell celda(Phrase p, Color fondo, float pad) {
        PdfPCell c = p == null ? new PdfPCell() : new PdfPCell(p);
        c.setBackgroundColor(fondo);
        c.setBorder(Rectangle.NO_BORDER);
        c.setPadding(pad);
        return c;
    }

    private static String fh(LocalDateTime t) {
        return t == null ? "—" : t.format(FH);
    }

    private static String txt(Object o) {
        return o == null ? "—" : o.toString();
    }

    private static String fecha(Object o) {
        if (o == null) return "—";
        try {
            return LocalDateTime.parse(o.toString()).format(FH);
        } catch (Exception e) {
            return o.toString();
        }
    }

    @SuppressWarnings("unchecked")
    private static String analisis(Object o) {
        if (!(o instanceof List<?> l) || l.isEmpty()) return "—";
        StringBuilder sb = new StringBuilder();
        for (Object x : l) {
            if (x instanceof Map<?, ?> m && m.get("nombre") != null) {
                if (!sb.isEmpty()) sb.append(", ");
                sb.append(m.get("nombre"));
            }
        }
        return sb.isEmpty() ? "—" : sb.toString();
    }

    private static String pago(Object o) {
        if (!(o instanceof Map<?, ?> m)) return "—";
        String metodo = txt(m.get("metodo")), estado = txt(m.get("estado"));
        return METODOS.getOrDefault(metodo, metodo) + " · " + PAGOS.getOrDefault(estado, estado);
    }

    private static String soles(Object o) {
        if (o == null) return "—";
        try {
            return "S/ " + new BigDecimal(o.toString()).stripTrailingZeros().toPlainString();
        } catch (Exception e) {
            return o.toString();
        }
    }

    private final class Pie extends PdfPageEventHelper {
        @Override
        public void onEndPage(PdfWriter w, Document d) {
            PdfContentByte cb = w.getDirectContent();
            ColumnText.showTextAligned(cb, Element.ALIGN_LEFT,
                    new Phrase("Documento personal y confidencial · Laboratorio Clínico Virgen de las Nieves", f(8, false, GRIS)), 40, 30, 0);
            ColumnText.showTextAligned(cb, Element.ALIGN_RIGHT, new Phrase("Página " + w.getPageNumber(), f(8, false, GRIS)), 555, 30, 0);
        }
    }
}
