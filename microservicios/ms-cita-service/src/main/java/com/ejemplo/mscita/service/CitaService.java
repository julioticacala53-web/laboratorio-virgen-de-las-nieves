package com.ejemplo.mscita.service;

import com.ejemplo.mscita.comun.SesionUsuario;
import com.ejemplo.mscita.dto.CitaDtos.*;
import com.ejemplo.mscita.entity.EstadoCita;
import com.ejemplo.mscita.entity.Modalidad;

import java.time.LocalDate;
import java.util.Collection;
import java.util.List;
import java.util.Map;

public interface CitaService {

    // Paciente
    CitaDto reservar(SesionUsuario paciente, NuevaCita req);

    List<CitaDto> delPaciente(Long pacienteId);

    CitaDto detalleDelPaciente(SesionUsuario paciente, Long id);

    CitaDto cancelar(SesionUsuario paciente, Long id);

    List<String> ocupados(LocalDate dia, Modalidad modalidad);

    // Personal del laboratorio
    List<CitaDto> delDia(LocalDate dia);

    List<CitaDto> porEstados(Collection<EstadoCita> estados);

    CitaDto detalle(Long id);

    CitaDto cambiarEstado(Long id, CambioEstado req, SesionUsuario quien);

    CitaDto asignarMedico(Long id, Long medicoId, SesionUsuario quien);

    ResumenDto resumen(LocalDate dia);

    // Para otros microservicios
    List<CitaDto> buscarVarias(Collection<Long> ids);

    List<CitaDto> casosDelMedico(Long medicoId, String q);

    Map<Long, Long> conteoPorPaciente(Collection<Long> pacienteIds);

    CitaDto registrarEvento(Long id, NuevoEvento evento);
}
