package com.ejemplo.mspago.service.impl;

import com.ejemplo.mspago.dto.PagoDtos.Yape;
import com.ejemplo.mspago.entity.Configuracion;
import com.ejemplo.mspago.repository.ConfiguracionRepository;
import com.ejemplo.mspago.service.ConfiguracionService;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Optional;

/** Datos de Yape del laboratorio. Se guardan en la base y los edita el administrador. */
@Service
@RequiredArgsConstructor
public class ConfiguracionServiceImpl implements ConfiguracionService {

    private final ConfiguracionRepository configuracionRepository;

    @Value("${app.yape.numero:}")
    private String numeroInicial;
    @Value("${app.yape.titular:}")
    private String titularInicial;

    @Override
    @Transactional(readOnly = true)
    public Yape yape() {
        String num = texto("yape_numero").orElse(numeroInicial);
        String tit = texto("yape_titular").orElse(titularInicial);
        return new Yape(num == null || num.isBlank() ? null : num, tit == null || tit.isBlank() ? null : tit, qr().isPresent());
    }

    @Override
    @Transactional
    public void guardarYape(String numero, String titular) {
        guardar("yape_numero", c -> c.setTexto(numero));
        guardar("yape_titular", c -> c.setTexto(titular));
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<byte[]> qr() {
        return configuracionRepository.findById("yape_qr").map(Configuracion::getBinario);
    }

    @Override
    @Transactional
    public void guardarQr(byte[] png) {
        guardar("yape_qr", c -> c.setBinario(png));
    }

    private Optional<String> texto(String clave) {
        return configuracionRepository.findById(clave).map(Configuracion::getTexto);
    }

    private void guardar(String clave, java.util.function.Consumer<Configuracion> cambio) {
        Configuracion c = configuracionRepository.findById(clave).orElseGet(() -> new Configuracion(clave));
        cambio.accept(c);
        configuracionRepository.save(c);
    }
}
