package com.ejemplo.mspago.service;

import com.ejemplo.mspago.dto.PagoDtos.Billetera;
import com.ejemplo.mspago.dto.PagoDtos.Transferencia;

import java.util.Optional;

/** Datos de cobro del laboratorio: Yape, Plin y cuenta para transferencias. */
public interface ConfiguracionService {

    /** tipo = "yape" o "plin". */
    Billetera billetera(String tipo);

    void guardarBilletera(String tipo, String numero, String titular);

    Optional<byte[]> qr(String tipo);

    void guardarQr(String tipo, byte[] png);

    void quitarBilletera(String tipo);

    Transferencia transferencia();

    void guardarTransferencia(Transferencia t);

    void quitarTransferencia();
}
