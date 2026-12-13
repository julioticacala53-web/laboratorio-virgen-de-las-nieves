package com.ejemplo.msresultado.repository;

import com.ejemplo.msresultado.entity.Resultado;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;

import java.time.LocalDateTime;
import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface ResultadoRepository extends JpaRepository<Resultado, Long> {

    @EntityGraph(attributePaths = "items")
    Optional<Resultado> findByCitaId(Long citaId);

    @EntityGraph(attributePaths = "items")
    List<Resultado> findByCitaIdIn(Collection<Long> citaIds);

    Optional<Resultado> findByCodigoVerificacion(String codigo);

    boolean existsByCodigoVerificacion(String codigo);

    /** Validación atómica: solo prospera si nadie la validó antes (evita dobles validaciones simultáneas). */
    @Modifying(clearAutomatically = true, flushAutomatically = true)
    @Query("""
            update Resultado r set r.validadoPorId = :uid, r.validadoPor = :nombre, r.validadoCargo = :cargo,
              r.validadoEn = :en, r.codigoVerificacion = :codigo where r.id = :id and r.validadoEn is null""")
    int validar(Long id, Long uid, String nombre, String cargo, LocalDateTime en, String codigo);

    /** Historial validado del paciente (para comparar con el resultado anterior y el gráfico de evolución). */
    @EntityGraph(attributePaths = "items")
    List<Resultado> findByPacienteIdAndValidadoEnIsNotNullOrderByCitaFechaHoraAsc(Long pacienteId);
}
