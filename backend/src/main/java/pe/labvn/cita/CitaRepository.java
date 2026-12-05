package pe.labvn.cita;

import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import pe.labvn.usuario.Usuario;

import java.time.LocalDateTime;
import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface CitaRepository extends JpaRepository<Cita, Long> {

    @EntityGraph(attributePaths = {"analisis", "paciente", "medico", "pago"})
    List<Cita> findByPacienteOrderByFechaHoraDesc(Usuario paciente);

    @EntityGraph(attributePaths = {"analisis", "paciente", "medico", "pago"})
    List<Cita> findByPacienteIdOrderByFechaHoraDesc(Long pacienteId);

    @EntityGraph(attributePaths = {"analisis", "paciente", "medico", "pago"})
    List<Cita> findByFechaHoraBetweenOrderByFechaHoraAsc(LocalDateTime desde, LocalDateTime hasta);

    @EntityGraph(attributePaths = {"analisis", "paciente", "medico", "pago"})
    List<Cita> findByEstadoInOrderByFechaHoraAsc(Collection<EstadoCita> estados);

    @EntityGraph(attributePaths = {"analisis", "paciente", "medico", "pago"})
    @Query("""
            select c from Cita c where c.medico = :m and c.estado <> pe.labvn.cita.EstadoCita.CANCELADA and (:q = ''
              or lower(concat(c.paciente.nombres, ' ', c.paciente.apellidos)) like concat('%', :q, '%')
              or c.paciente.dni like concat('%', :q, '%') or lower(c.codigo) like concat('%', :q, '%'))
            order by c.fechaHora desc""")
    List<Cita> casosDelMedico(@Param("m") Usuario medico, @Param("q") String q);

    @EntityGraph(attributePaths = {"analisis", "paciente", "medico", "pago"})  // eventos se cargan aparte (evita filas duplicadas)
    Optional<Cita> findWithEventosById(Long id);

    long countByFechaHoraAndModalidadAndEstadoNot(LocalDateTime fechaHora, Modalidad modalidad, EstadoCita estado);

    boolean existsByPacienteAndFechaHoraAndEstadoNot(Usuario p, LocalDateTime fh, EstadoCita estado);

    long countByPacienteAndEstadoAndFechaHoraAfter(Usuario p, EstadoCita estado, LocalDateTime desde);

    long countByCodigoStartingWith(String prefijo);

    boolean existsByCodigoMuestra(String codigo);

    long countByPacienteId(Long pacienteId);

    List<Cita> findByFechaHoraBetweenAndModalidadAndEstadoNot(LocalDateTime desde, LocalDateTime hasta, Modalidad modalidad, EstadoCita estado);

    @Query(value = "SELECT count(*) FROM (SELECT pg_advisory_xact_lock(:k)) x", nativeQuery = true)
    long bloquear(@Param("k") long clave);
}
