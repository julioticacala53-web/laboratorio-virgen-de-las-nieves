package com.ejemplo.msanalisis.service;

import com.ejemplo.msanalisis.comun.SesionUsuario;
import com.ejemplo.msanalisis.dto.AnalisisDto;
import com.ejemplo.msanalisis.dto.AnalisisReq;

import java.util.List;
import java.util.Optional;

public interface AnalisisService {

    List<AnalisisDto> listarActivos(String q, String categoria);

    Optional<AnalisisDto> buscarPorId(Long id);

    List<AnalisisDto> buscarVarios(List<Long> ids);

    List<AnalisisDto> listarTodos();

    AnalisisDto crear(AnalisisReq r, SesionUsuario quien);

    AnalisisDto actualizar(Long id, AnalisisReq r, SesionUsuario quien);

    void desactivar(Long id, SesionUsuario quien);
}
