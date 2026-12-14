package com.ejemplo.mspago.service;

import com.ejemplo.mspago.comun.SesionUsuario;
import com.ejemplo.mspago.dto.PagoDto;
import com.ejemplo.mspago.dto.PagoDtos.CobroSede;
import com.ejemplo.mspago.dto.PagoDtos.PagoNuevo;
import org.springframework.web.multipart.MultipartFile;

import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Optional;

public interface PagoService {

    Map<String, Object> reportar(SesionUsuario paciente, Long citaId, String metodo, String operacion, String celular, String banco, MultipartFile captura);

    List<Map<String, Object>> porConfirmar();

    Optional<byte[]> comprobante(Long citaId);

    Map<String, Object> revisar(Long citaId, boolean aprobar, String motivo, SesionUsuario quien);

    // Para ms-cita-service
    PagoDto crear(PagoNuevo req);

    List<PagoDto> deCitas(Collection<Long> citaIds);

    PagoDto cobrarEnSede(Long citaId, CobroSede cobro);

    long contarPorConfirmar();
}
