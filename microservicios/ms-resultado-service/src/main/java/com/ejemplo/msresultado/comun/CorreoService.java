package com.ejemplo.msresultado.comun;

import jakarta.mail.internet.InternetAddress;
import jakarta.mail.internet.MimeMessage;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;
import org.springframework.web.util.HtmlUtils;

import java.nio.charset.StandardCharsets;

/**
 * Envío de correos transaccionales (verificación, recuperación, invitaciones, avisos).
 * Se envían en segundo plano para que la respuesta de la API no espere al servidor SMTP.
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class CorreoService {

    private final JavaMailSender mail;

    @Value("${app.correo.remitente}")
    private String remitente;
    @Value("${app.correo.nombre}")
    private String nombreRemitente;
    @Value("${app.url}")
    private String appUrl;

    public String url(String ruta) {
        return appUrl.replaceAll("/+$", "") + ruta;
    }

    @Async
    public void enviar(String para, String asunto, String titulo, String saludo, String[] parrafos, String boton, String enlace, String nota) {
        try {
            MimeMessage m = mail.createMimeMessage();
            MimeMessageHelper h = new MimeMessageHelper(m, true, StandardCharsets.UTF_8.name());
            h.setFrom(new InternetAddress(remitente, nombreRemitente, StandardCharsets.UTF_8.name()));
            h.setTo(para);
            h.setSubject(asunto);
            h.setText(texto(saludo, parrafos, boton, enlace, nota), html(titulo, saludo, parrafos, boton, enlace, nota));
            mail.send(m);
            log.info("Correo '{}' enviado a {}", asunto, ocultar(para));
        } catch (Exception e) {
            log.error("No se pudo enviar el correo '{}' a {}: {}", asunto, ocultar(para), e.getMessage());
        }
    }

    private static String ocultar(String email) {
        int at = email.indexOf('@');
        return at <= 1 ? "***" : email.charAt(0) + "***" + email.substring(at);
    }

    private static String e(String s) { return HtmlUtils.htmlEscape(s == null ? "" : s); }

    private String texto(String saludo, String[] parrafos, String boton, String enlace, String nota) {
        StringBuilder sb = new StringBuilder(saludo).append("\n\n");
        for (String p : parrafos) sb.append(p).append("\n\n");
        if (enlace != null) sb.append(boton).append(": ").append(enlace).append("\n\n");
        if (nota != null) sb.append(nota).append("\n\n");
        return sb.append("Laboratorio Clínico Virgen de las Nieves").toString();
    }

    private String html(String titulo, String saludo, String[] parrafos, String boton, String enlace, String nota) {
        StringBuilder ps = new StringBuilder();
        for (String p : parrafos) ps.append("<p style=\"margin:0 0 14px;line-height:1.6\">").append(e(p)).append("</p>");
        String btn = enlace == null ? "" : """
                <p style="margin:26px 0"><a href="%s" style="background:#15181C;color:#fff;text-decoration:none;font-weight:700;padding:14px 26px;border-radius:10px;display:inline-block">%s</a></p>
                <p style="font-size:13px;color:#6F6A61;margin:0 0 14px">Si el botón no funciona, copia este enlace en tu navegador:<br><span style="color:#15181C;word-break:break-all">%s</span></p>
                """.formatted(e(enlace), e(boton), e(enlace));
        String n = nota == null ? "" : "<p style=\"font-size:13px;color:#6F6A61;margin:18px 0 0;padding-top:14px;border-top:1px solid #E2DDD2\">" + e(nota) + "</p>";
        return """
                <!doctype html><html lang="es"><body style="margin:0;background:#F5F3EE;font-family:Segoe UI,Roboto,Arial,sans-serif;color:#10222f">
                <table role="presentation" width="100%%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:28px 12px">
                <table role="presentation" width="100%%" style="max-width:560px;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 6px 24px rgba(18,63,92,.08)">
                <tr><td style="background:#15181C;padding:22px 30px;color:#fff">
                  <div style="font-size:12px;letter-spacing:.12em;text-transform:uppercase;opacity:.75">Laboratorio Clínico</div>
                  <div style="font-size:20px;font-weight:800">Virgen de las Nieves</div></td></tr>
                <tr><td style="padding:30px">
                  <h1 style="font-size:22px;margin:0 0 16px;color:#15181C">%s</h1>
                  <p style="margin:0 0 14px;font-weight:600">%s</p>%s%s%s
                </td></tr>
                <tr><td style="background:#ECE8DF;padding:16px 30px;font-size:12px;color:#6F6A61">
                  Este es un mensaje automático, no respondas a este correo. Si no reconoces esta acción, ignóralo: tu cuenta sigue segura.<br>
                  Tus datos se tratan conforme a la Ley N° 29733 de Protección de Datos Personales.</td></tr>
                </table></td></tr></table></body></html>
                """.formatted(e(titulo), e(saludo), ps, btn, n);
    }
}
