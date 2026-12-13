package com.ejemplo.mspago.comun;

import org.springframework.http.HttpStatus;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;

/**
 * Validación de imágenes subidas: se revisa el contenido real (firma del archivo), no la extensión,
 * y se vuelve a codificar como PNG. Así se descarta cualquier contenido escondido (scripts, metadatos, polyglots).
 */
public final class Imagenes {
    private Imagenes() {}

    public static final long MAX_BYTES = 2 * 1024 * 1024;

    public static byte[] limpiar(MultipartFile f) {
        if (f == null || f.isEmpty()) throw error("Adjunta una imagen");
        if (f.getSize() > MAX_BYTES) throw error("La imagen pesa más de 2 MB");
        try {
            byte[] b = f.getBytes();
            boolean png = b.length > 8 && (b[0] & 0xFF) == 0x89 && b[1] == 'P' && b[2] == 'N' && b[3] == 'G';
            boolean jpg = b.length > 3 && (b[0] & 0xFF) == 0xFF && (b[1] & 0xFF) == 0xD8 && (b[2] & 0xFF) == 0xFF;
            if (!png && !jpg) throw error("Solo se aceptan imágenes JPG o PNG");
            BufferedImage img = ImageIO.read(new ByteArrayInputStream(b));
            if (img == null || img.getWidth() > 6000 || img.getHeight() > 6000) throw error("La imagen no es válida");
            // Reducir capturas muy grandes para ahorrar espacio
            int max = 1400;
            if (img.getWidth() > max || img.getHeight() > max) {
                double k = Math.min((double) max / img.getWidth(), (double) max / img.getHeight());
                BufferedImage r = new BufferedImage((int) (img.getWidth() * k), (int) (img.getHeight() * k), BufferedImage.TYPE_INT_RGB);
                var g = r.createGraphics();
                g.setRenderingHint(java.awt.RenderingHints.KEY_INTERPOLATION, java.awt.RenderingHints.VALUE_INTERPOLATION_BILINEAR);
                g.drawImage(img, 0, 0, r.getWidth(), r.getHeight(), null);
                g.dispose();
                img = r;
            }
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            ImageIO.write(img, "png", out);
            return out.toByteArray();
        } catch (IOException e) {
            throw error("No se pudo leer la imagen");
        }
    }

    private static ResponseStatusException error(String m) {
        return new ResponseStatusException(HttpStatus.BAD_REQUEST, m);
    }
}
