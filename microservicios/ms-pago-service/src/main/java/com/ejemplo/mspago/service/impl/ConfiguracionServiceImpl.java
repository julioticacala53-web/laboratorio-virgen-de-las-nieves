package com.ejemplo.mspago.service.impl;

import com.ejemplo.mspago.dto.PagoDtos.Billetera;
import com.ejemplo.mspago.dto.PagoDtos.Transferencia;
import com.ejemplo.mspago.entity.Configuracion;
import com.ejemplo.mspago.repository.ConfiguracionRepository;
import com.ejemplo.mspago.service.ConfiguracionService;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Optional;
import java.util.function.Consumer;

/**
 * Datos de cobro del laboratorio. Se guardan en la tabla configuracion (clave → texto o imagen)
 * y los edita el administrador: yape_*, plin_* y trans_*.
 */
@Service
@RequiredArgsConstructor
public class ConfiguracionServiceImpl implements ConfiguracionService {

    private static final List<String> BILLETERAS = List.of("yape", "plin");

    private final ConfiguracionRepository configuracionRepository;

    @Value("${app.yape.numero:}")
    private String yapeInicial;
    @Value("${app.yape.titular:}")
    private String titularInicial;

    @Override
    @Transactional(readOnly = true)
    public Billetera billetera(String tipo) {
        String t = validar(tipo);
        String num = texto(t + "_numero").orElse("yape".equals(t) ? yapeInicial : null);
        String tit = texto(t + "_titular").orElse("yape".equals(t) ? titularInicial : null);
        return new Billetera(vacio(num) ? null : num, vacio(tit) ? null : tit, qr(t).isPresent());
    }

    @Override
    @Transactional
    public void guardarBilletera(String tipo, String numero, String titular) {
        String t = validar(tipo);
        guardar(t + "_numero", c -> c.setTexto(numero));
        guardar(t + "_titular", c -> c.setTexto(titular));
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<byte[]> qr(String tipo) {
        return configuracionRepository.findById(validar(tipo) + "_qr").map(Configuracion::getBinario).filter(b -> b != null && b.length > 0);
    }

    @Override
    @Transactional
    public void guardarQr(String tipo, byte[] png) {
        guardar(validar(tipo) + "_qr", c -> c.setBinario(png));
    }

    @Override
    @Transactional
    public void quitarBilletera(String tipo) {
        String t = validar(tipo);
        // Se guarda vacío (y no se borra) para que el valor inicial del .env no vuelva a aparecer.
        guardar(t + "_numero", c -> c.setTexto(""));
        guardar(t + "_titular", c -> c.setTexto(""));
        configuracionRepository.deleteById(t + "_qr");
    }

    @Override
    @Transactional(readOnly = true)
    public Transferencia transferencia() {
        String cuenta = texto("trans_cuenta").orElse(null);
        if (vacio(cuenta)) return null;
        return new Transferencia(texto("trans_banco").orElse(""), texto("trans_titular").orElse(""), cuenta, texto("trans_cci").orElse(""));
    }

    @Override
    @Transactional
    public void guardarTransferencia(Transferencia t) {
        guardar("trans_banco", c -> c.setTexto(t.banco()));
        guardar("trans_titular", c -> c.setTexto(t.titular()));
        guardar("trans_cuenta", c -> c.setTexto(t.cuenta()));
        guardar("trans_cci", c -> c.setTexto(t.cci()));
    }

    @Override
    @Transactional
    public void quitarTransferencia() {
        for (String k : List.of("trans_banco", "trans_titular", "trans_cuenta", "trans_cci")) configuracionRepository.deleteById(k);
    }

    private static String validar(String tipo) {
        String t = tipo == null ? "" : tipo.toLowerCase();
        if (!BILLETERAS.contains(t)) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Método de pago desconocido");
        return t;
    }

    private static boolean vacio(String s) {
        return s == null || s.isBlank();
    }

    private Optional<String> texto(String clave) {
        return configuracionRepository.findById(clave).map(Configuracion::getTexto);
    }

    private void guardar(String clave, Consumer<Configuracion> cambio) {
        Configuracion c = configuracionRepository.findById(clave).orElseGet(() -> new Configuracion(clave));
        cambio.accept(c);
        configuracionRepository.save(c);
    }
}
