package com.ejemplo.msusuario.controller;

import com.ejemplo.msusuario.comun.Auditar;
import com.ejemplo.msusuario.comun.UsuarioActual;
import com.ejemplo.msusuario.entity.Rol;
import com.ejemplo.msusuario.entity.Usuario;
import com.ejemplo.msusuario.feign.CitaFeign;
import com.ejemplo.msusuario.repository.UsuarioRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

/** Panel del personal: búsqueda de pacientes (con su historial de citas) y lista de médicos. */
@RestController
@RequestMapping("/api/personal")
@RequiredArgsConstructor
public class PersonalUsuariosController {

    private final UsuarioRepository usuarios;
    private final CitaFeign citaFeign;
    private final UsuarioActual actual;
    private final Auditar auditoria;

    public record PacienteDto(Long id, String nombre, String dni, String email, String celular, LocalDate fechaNacimiento,
                              String sexo, boolean verificado, boolean activo, long citas) {}

    public record MedicoDto(Long id, String nombre, String cmp, String especialidad) {}

    @GetMapping("/pacientes")
    @Transactional(readOnly = true)
    public List<PacienteDto> pacientes(@RequestParam(defaultValue = "") String q) {
        String f = q.trim().toLowerCase();
        List<Usuario> lista = f.length() < 2 ? usuarios.buscar(List.of(Rol.PACIENTE), "").stream().limit(30).toList()
                : usuarios.buscar(List.of(Rol.PACIENTE), f).stream().limit(50).toList();
        Map<Long, Long> conteo = lista.isEmpty() ? Map.of() : citaFeign.conteo(lista.stream().map(Usuario::getId).toList());
        return lista.stream().map(u -> new PacienteDto(u.getId(), u.getNombreCompleto(), u.getDni(), u.getEmail(), u.getCelular(),
                u.getFechaNacimiento(), u.getSexo(), u.isEmailVerificado(), u.isActivo(), conteo.getOrDefault(u.getId(), 0L))).toList();
    }

    @GetMapping("/pacientes/{id}")
    @Transactional(readOnly = true)
    public List<Map<String, Object>> citasDePaciente(@PathVariable Long id) {
        Usuario p = usuarios.findById(id).filter(u -> u.getRol() == Rol.PACIENTE)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Paciente no encontrado"));
        auditoria.registrar(actual.get(), "HISTORIAL_CONSULTADO", "Paciente DNI " + p.getDni());
        return citaFeign.delPaciente(id);
    }

    @GetMapping("/medicos")
    public List<MedicoDto> medicos() {
        return usuarios.findByRolAndActivoTrueOrderByApellidosAsc(Rol.MEDICO).stream()
                .filter(Usuario::isEmailVerificado)
                .map(m -> new MedicoDto(m.getId(), m.getNombreFirma(), m.getCmp(), m.getEspecialidad())).toList();
    }
}
