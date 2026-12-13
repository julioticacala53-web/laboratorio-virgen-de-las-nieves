package com.ejemplo.msresultado.service;

import com.ejemplo.msresultado.comun.SesionUsuario;
import com.ejemplo.msresultado.dto.ResultadoDtos.*;
import org.springframework.http.ResponseEntity;

import java.util.List;

public interface ResultadoService {

    InformeDto informe(Long citaId, SesionUsuario quien);

    ResponseEntity<byte[]> pdf(Long citaId, SesionUsuario quien);

    List<SerieDto> evolucion(Long pacienteId);

    List<CasoDto> casosDelMedico(SesionUsuario medico, String q);

    Plantilla plantilla(Long citaId);

    InformeDto registrar(Long citaId, NuevoResultado req, SesionUsuario quien);

    InformeDto validar(Long citaId, SesionUsuario quien);

    void devolver(Long citaId, String nota, SesionUsuario quien);

    Verificacion verificarPublico(String codigo);
}
