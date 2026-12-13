package com.ejemplo.msauditoria.service;

import com.ejemplo.msauditoria.dto.Actividad;
import com.ejemplo.msauditoria.dto.Pagina;
import com.ejemplo.msauditoria.dto.RegistroAuditoria;
import com.ejemplo.msauditoria.entity.Auditoria;

import java.util.List;
import java.util.Map;

public interface AuditoriaService {

    void registrar(RegistroAuditoria r);

    Pagina<Auditoria> buscar(String accion, String q, int pagina);

    Map<String, Object> verificar();

    List<Actividad> actividad(Long usuarioId, String email);
}
