package pe.labvn.pago;

import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

/** Datos de Yape del laboratorio. Se guardan en la base y los edita el administrador. */
@Service
@RequiredArgsConstructor
public class ConfiguracionService {

    private final JdbcTemplate jdbc;

    @Value("${app.yape.numero:}")
    private String numeroInicial;
    @Value("${app.yape.titular:}")
    private String titularInicial;

    public record Yape(String numero, String titular, boolean tieneQr) {}

    public Yape yape() {
        String num = texto("yape_numero").orElse(numeroInicial);
        String tit = texto("yape_titular").orElse(titularInicial);
        return new Yape(num == null || num.isBlank() ? null : num, tit == null || tit.isBlank() ? null : tit, qr().isPresent());
    }

    public void guardarYape(String numero, String titular) {
        guardarTexto("yape_numero", numero);
        guardarTexto("yape_titular", titular);
    }

    public Optional<byte[]> qr() {
        List<byte[]> r = jdbc.query("SELECT binario FROM configuracion WHERE clave = 'yape_qr' AND binario IS NOT NULL", (rs, i) -> rs.getBytes(1));
        return r.stream().findFirst();
    }

    public void guardarQr(byte[] png) {
        jdbc.update("INSERT INTO configuracion (clave, binario) VALUES ('yape_qr', ?) ON CONFLICT (clave) DO UPDATE SET binario = EXCLUDED.binario", (Object) png);
    }

    private Optional<String> texto(String clave) {
        return jdbc.query("SELECT texto FROM configuracion WHERE clave = ?", (rs, i) -> rs.getString(1), clave).stream().findFirst();
    }

    private void guardarTexto(String clave, String valor) {
        jdbc.update("INSERT INTO configuracion (clave, texto) VALUES (?, ?) ON CONFLICT (clave) DO UPDATE SET texto = EXCLUDED.texto", clave, valor);
    }
}
