package com.ejemplo.mspago.service;

import com.ejemplo.mspago.dto.PagoDtos.Yape;

import java.util.Optional;

public interface ConfiguracionService {

    Yape yape();

    void guardarYape(String numero, String titular);

    Optional<byte[]> qr();

    void guardarQr(byte[] png);
}
