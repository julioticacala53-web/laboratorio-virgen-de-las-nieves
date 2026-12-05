package pe.labvn.resultado;

import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface ResultadoRepository extends JpaRepository<Resultado, Long> {

    @EntityGraph(attributePaths = {"items", "cita", "cita.paciente", "cita.medico"})
    Optional<Resultado> findByCitaId(Long citaId);

    @EntityGraph(attributePaths = {"cita", "cita.paciente", "cita.analisis"})
    Optional<Resultado> findByCodigoVerificacion(String codigo);

    boolean existsByCodigoVerificacion(String codigo);

    /** Validación atómica: solo prospera si nadie la validó antes (evita dobles validaciones simultáneas). */
    @org.springframework.data.jpa.repository.Modifying(clearAutomatically = true, flushAutomatically = true)
    @org.springframework.data.jpa.repository.Query("""
            update Resultado r set r.validadoPorId = :uid, r.validadoPor = :nombre, r.validadoCargo = :cargo,
              r.validadoEn = :en, r.codigoVerificacion = :codigo where r.id = :id and r.validadoEn is null""")
    int validar(Long id, Long uid, String nombre, String cargo, java.time.LocalDateTime en, String codigo);

    /** Historial validado del paciente (para comparar con el resultado anterior y el gráfico de evolución). */
    @EntityGraph(attributePaths = {"items", "cita"})
    List<Resultado> findByCitaPacienteIdAndValidadoEnIsNotNullOrderByCitaFechaHoraAsc(Long pacienteId);
}
