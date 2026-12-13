package com.ejemplo.msresultado.service;

import com.ejemplo.msresultado.dto.ResultadoDtos.InformeDto;
import com.ejemplo.msresultado.dto.ResultadoDtos.ItemDto;

import com.google.zxing.BarcodeFormat;
import com.google.zxing.EncodeHintType;
import com.google.zxing.common.BitMatrix;
import com.google.zxing.qrcode.QRCodeWriter;
import com.google.zxing.qrcode.decoder.ErrorCorrectionLevel;
import com.lowagie.text.*;
import com.lowagie.text.pdf.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Service;

import java.awt.Color;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.time.format.DateTimeFormatter;
import java.util.Map;

/** Informe de resultados en PDF (RF-05.11) con firma del profesional y QR de verificación. */
@Service
public class PdfService {

    private static final Color AZUL = new Color(0x15, 0x18, 0x1C);
    private static final Color ROJO = new Color(0xB8, 0x32, 0x2A);
    private static final Color GRIS = new Color(0x6F, 0x6A, 0x61);
    private static final Color FONDO = new Color(0xF5, 0xF3, 0xEE);
    private static final Color LINEA = new Color(0xE2, 0xDD, 0xD2);
    private static final DateTimeFormatter F = DateTimeFormatter.ofPattern("dd/MM/yyyy");
    private static final DateTimeFormatter FH = DateTimeFormatter.ofPattern("dd/MM/yyyy HH:mm");

    private final BaseFont normal;
    private final BaseFont negrita;
    private final String appUrl;

    public PdfService(@Value("${app.url}") String appUrl) throws IOException {
        this.appUrl = appUrl.replaceAll("/+$", "");
        this.normal = fuente("fonts/LiberationSans-Regular.ttf");
        this.negrita = fuente("fonts/LiberationSans-Bold.ttf");
    }

    private static BaseFont fuente(String ruta) throws IOException {
        byte[] b = new ClassPathResource(ruta).getContentAsByteArray();
        return BaseFont.createFont(ruta.substring(ruta.lastIndexOf('/') + 1), BaseFont.IDENTITY_H, BaseFont.EMBEDDED, true, b, null);
    }

    private Font f(float t, boolean bold, Color c) {
        return new Font(bold ? negrita : normal, t, Font.NORMAL, c);
    }

    public byte[] generar(InformeDto inf) {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        Document doc = new Document(PageSize.A4, 40, 40, 40, 70);
        PdfWriter w = PdfWriter.getInstance(doc, out);
        w.setPageEvent(new PiePagina(inf));
        doc.addTitle("Informe de resultados " + inf.codigo());
        doc.addAuthor("Laboratorio Clínico Virgen de las Nieves");
        doc.addCreator("Portal web del laboratorio");
        doc.open();

        // Encabezado
        PdfPTable cab = new PdfPTable(new float[]{3, 2});
        cab.setWidthPercentage(100);
        PdfPCell izq = celda(null, AZUL, 16);
        izq.addElement(new Paragraph("LABORATORIO CLÍNICO", f(9, true, new Color(0x9B, 0x95, 0x8A))));
        izq.addElement(new Paragraph("Virgen de las Nieves", f(20, true, Color.WHITE)));
        izq.addElement(new Paragraph("Servicio Médico de Apoyo · Patología Clínica", f(9, false, new Color(0xD9, 0xD4, 0xC9))));
        cab.addCell(izq);
        PdfPCell der = celda(null, AZUL, 16);
        der.setHorizontalAlignment(Element.ALIGN_RIGHT);
        Paragraph t = new Paragraph("INFORME DE RESULTADOS", f(11, true, Color.WHITE));
        t.setAlignment(Element.ALIGN_RIGHT);
        der.addElement(t);
        Paragraph o = new Paragraph("Orden " + inf.codigo(), f(10, false, new Color(0xD9, 0xD4, 0xC9)));
        o.setAlignment(Element.ALIGN_RIGHT);
        der.addElement(o);
        if (inf.codigoMuestra() != null) {
            Paragraph m = new Paragraph("Muestra " + inf.codigoMuestra(), f(10, false, new Color(0xD9, 0xD4, 0xC9)));
            m.setAlignment(Element.ALIGN_RIGHT);
            der.addElement(m);
        }
        cab.addCell(der);
        doc.add(cab);

        // Datos del paciente
        PdfPTable datos = new PdfPTable(4);
        datos.setWidthPercentage(100);
        datos.setSpacingBefore(14);
        dato(datos, "Paciente", inf.paciente());
        dato(datos, "DNI", inf.dni());
        dato(datos, "Edad / sexo", (inf.edad() == null ? "—" : inf.edad() + " años") + " · " + ("F".equals(inf.sexo()) ? "Femenino" : "M".equals(inf.sexo()) ? "Masculino" : "—"));
        dato(datos, "Fecha de toma", inf.fechaToma().format(F));
        dato(datos, "Análisis", inf.analisis());
        dato(datos, "Médico", inf.medico() == null ? "—" : inf.medico());
        dato(datos, "Validado", inf.validadoEn() == null ? "PENDIENTE" : inf.validadoEn().format(FH));
        dato(datos, "Hallazgos", inf.fueraDeRango() == 0 ? "Todo en rango" : inf.fueraDeRango() + " fuera de rango");
        doc.add(datos);

        // Tabla de resultados
        PdfPTable tabla = new PdfPTable(new float[]{3.2f, 1.8f, 1.2f, 2.4f, 1.6f});
        tabla.setWidthPercentage(100);
        tabla.setSpacingBefore(16);
        tabla.setHeaderRows(1);
        for (String h : new String[]{"Prueba", "Resultado", "Unidad", "Valores de referencia", "Anterior"}) {
            PdfPCell c = celda(new Phrase(h, f(9, true, Color.WHITE)), AZUL, 7);
            tabla.addCell(c);
        }
        boolean par = false;
        for (ItemDto i : inf.items()) {
            Color fondo = par ? FONDO : Color.WHITE;
            par = !par;
            tabla.addCell(celda(new Phrase(i.prueba(), f(10, true, AZUL)), fondo, 7));
            Phrase val = new Phrase(i.valor().toPlainString(), f(10.5f, true, i.bandera() == 0 ? new Color(0x10, 0x22, 0x2F) : ROJO));
            if (i.bandera() != 0) val.add(new Chunk(i.bandera() > 0 ? "  ALTO" : "  BAJO", f(8, true, ROJO)));
            tabla.addCell(celda(val, fondo, 7));
            tabla.addCell(celda(new Phrase(i.unidad(), f(9, false, GRIS)), fondo, 7));
            tabla.addCell(celda(new Phrase(rango(i), f(9, false, GRIS)), fondo, 7));
            String ant = i.anterior() == null ? "—" : i.anterior().toPlainString() + " (" + i.fechaAnterior().format(DateTimeFormatter.ofPattern("dd/MM/yy")) + ")";
            tabla.addCell(celda(new Phrase(ant, f(8.5f, false, GRIS)), fondo, 7));
        }
        doc.add(tabla);

        if (inf.observacion() != null) {
            Paragraph obs = new Paragraph();
            obs.setSpacingBefore(12);
            obs.add(new Chunk("Observación: ", f(10, true, AZUL)));
            obs.add(new Chunk(inf.observacion(), f(10, false, new Color(0x10, 0x22, 0x2F))));
            doc.add(obs);
        }

        // Firma y verificación
        PdfPTable firma = new PdfPTable(new float[]{4, 1.3f});
        firma.setWidthPercentage(100);
        firma.setSpacingBefore(26);
        firma.setKeepTogether(true);
        PdfPCell fi = celda(null, FONDO, 14);
        if (inf.publicado()) {
            fi.addElement(new Paragraph("Validado y emitido por", f(8.5f, false, GRIS)));
            fi.addElement(new Paragraph(inf.validadoPor(), f(12, true, AZUL)));
            fi.addElement(new Paragraph(inf.validadoCargo() == null ? "" : inf.validadoCargo(), f(9, false, GRIS)));
            fi.addElement(new Paragraph("Registró los valores: " + inf.registradoPor(), f(8.5f, false, GRIS)));
            Paragraph v = new Paragraph();
            v.setSpacingBefore(8);
            v.add(new Chunk("Código de verificación: ", f(9, false, GRIS)));
            v.add(new Chunk(inf.codigoVerificacion(), f(11, true, ROJO)));
            fi.addElement(v);
            fi.addElement(new Paragraph("Compruebe la autenticidad de este informe escaneando el código QR o en " + appUrl + "/verificar", f(8, false, GRIS)));
        } else {
            fi.addElement(new Paragraph("BORRADOR — PENDIENTE DE VALIDACIÓN. NO VÁLIDO COMO INFORME.", f(11, true, ROJO)));
        }
        firma.addCell(fi);
        PdfPCell qr = celda(null, FONDO, 10);
        qr.setHorizontalAlignment(Element.ALIGN_CENTER);
        if (inf.publicado()) {
            try {
                qr.addElement(qrImagen(w, appUrl + "/verificar/" + inf.codigoVerificacion(), 88));
            } catch (Exception ignored) {
                // sin QR si fallara la generación
            }
        }
        firma.addCell(qr);
        doc.add(firma);

        Paragraph aviso = new Paragraph("Los resultados deben ser interpretados por su médico tratante en el contexto clínico del paciente. "
                + "Este documento contiene datos personales de salud protegidos por la Ley N° 29733.", f(8, false, GRIS));
        aviso.setSpacingBefore(14);
        doc.add(aviso);
        doc.close();
        return out.toByteArray();
    }

    private static String rango(ItemDto i) {
        if (i.refMin() != null && i.refMax() != null) return i.refMin().toPlainString() + " – " + i.refMax().toPlainString();
        if (i.refMax() != null) return "Menor de " + i.refMax().toPlainString();
        if (i.refMin() != null) return "Mayor de " + i.refMin().toPlainString();
        return "—";
    }

    private void dato(PdfPTable t, String k, String v) {
        PdfPCell c = celda(null, Color.WHITE, 6);
        c.setBorder(Rectangle.BOTTOM);
        c.setBorderColor(LINEA);
        c.addElement(new Paragraph(k.toUpperCase(), f(7.5f, true, GRIS)));
        c.addElement(new Paragraph(v == null ? "—" : v, f(10, true, new Color(0x10, 0x22, 0x2F))));
        t.addCell(c);
    }

    private static PdfPCell celda(Phrase p, Color fondo, float pad) {
        PdfPCell c = p == null ? new PdfPCell() : new PdfPCell(p);
        c.setBackgroundColor(fondo);
        c.setBorder(Rectangle.NO_BORDER);
        c.setPadding(pad);
        c.setVerticalAlignment(Element.ALIGN_MIDDLE);
        return c;
    }

    /** QR vectorial (nítido al imprimir) dibujado a partir de la matriz de ZXing. */
    private static Image qrImagen(PdfWriter w, String texto, float lado) throws Exception {
        BitMatrix m = new QRCodeWriter().encode(texto, BarcodeFormat.QR_CODE, 0, 0,
                Map.of(EncodeHintType.ERROR_CORRECTION, ErrorCorrectionLevel.M, EncodeHintType.MARGIN, 1));
        float k = lado / m.getWidth();
        PdfTemplate tpl = w.getDirectContent().createTemplate(lado, lado);
        tpl.setColorFill(Color.WHITE);
        tpl.rectangle(0, 0, lado, lado);
        tpl.fill();
        tpl.setColorFill(AZUL);
        for (int y = 0; y < m.getHeight(); y++)
            for (int x = 0; x < m.getWidth(); x++)
                if (m.get(x, y)) tpl.rectangle(x * k, lado - (y + 1) * k, k, k);
        tpl.fill();
        Image img = Image.getInstance(tpl);
        img.setAlignment(Element.ALIGN_CENTER);
        return img;
    }

    private final class PiePagina extends PdfPageEventHelper {
        private final InformeDto inf;
        PiePagina(InformeDto inf) { this.inf = inf; }

        @Override
        public void onEndPage(PdfWriter w, Document d) {
            PdfContentByte cb = w.getDirectContent();
            cb.setColorStroke(LINEA);
            cb.moveTo(40, 52);
            cb.lineTo(d.getPageSize().getWidth() - 40, 52);
            cb.stroke();
            ColumnText.showTextAligned(cb, Element.ALIGN_LEFT, new Phrase("Laboratorio Clínico Virgen de las Nieves · Orden " + inf.codigo(), f(7.5f, false, GRIS)), 40, 38, 0);
            ColumnText.showTextAligned(cb, Element.ALIGN_RIGHT, new Phrase("Página " + w.getPageNumber(), f(7.5f, false, GRIS)), d.getPageSize().getWidth() - 40, 38, 0);
        }
    }
}
