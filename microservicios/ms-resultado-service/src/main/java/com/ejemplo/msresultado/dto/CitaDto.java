package com.ejemplo.msresultado.dto;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

/** La parte de la cita (ms-cita-service) que necesita el informe. */
public record CitaDto(Long id, String codigo, String codigoMuestra, LocalDateTime fechaHora, String estado, Long pacienteId,
                      String paciente, String dniPaciente, Long medicoId, String medico, String medicoSolicitante,
                      List<AnalisisDto> analisis, String pacienteNombres, String pacienteEmail, LocalDate pacienteNacimiento,
                      String pacienteSexo, String medicoEmail) {

    public String nombresAnalisis() {
        return analisis == null ? "" : String.join(", ", analisis.stream().map(AnalisisDto::nombre).toList());
    }
}
