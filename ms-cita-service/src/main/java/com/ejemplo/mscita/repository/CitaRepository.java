package com.ejemplo.mscita.repository;

import com.ejemplo.mscita.entity.Cita;
import com.ejemplo.mscita.entity.EstadoCita;
import com.ejemplo.mscita.entity.Modalidad;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.LocalDateTime;
import java.util.Collection;
import java.util.List;

public interface CitaRepository extends JpaRepository<Cita, Long> {

    List<Cita> findByPacienteIdOrderByFechaHoraDesc(Long pacienteId);

    List<Cita> findByFechaHoraBetweenOrderByFechaHoraAsc(LocalDateTime desde, LocalDateTime hasta);

    List<Cita> findByEstadoInOrderByFechaHoraAsc(Collection<EstadoCita> estados);

    List<Cita> findByIdIn(Collection<Long> ids);

    /** Casos asignados a un médico (RF-06), con búsqueda por paciente, DNI o código. */
    @Query("""
            select c from Cita c where c.medicoId = :m and c.estado <> com.ejemplo.mscita.entity.EstadoCita.CANCELADA and (:q = ''
              or lower(concat(c.pacienteNombres, ' ', c.pacienteApellidos)) like concat('%', :q, '%')
              or c.pacienteDni like concat('%', :q, '%') or lower(c.codigo) like concat('%', :q, '%'))
            order by c.fechaHora desc""")
    List<Cita> casosDelMedico(@Param("m") Long medicoId, @Param("q") String q);

    long countByFechaHoraAndModalidadAndEstadoNot(LocalDateTime fechaHora, Modalidad modalidad, EstadoCita estado);

    boolean existsByPacienteIdAndFechaHoraAndEstadoNot(Long pacienteId, LocalDateTime fh, EstadoCita estado);

    long countByPacienteIdAndEstadoAndFechaHoraAfter(Long pacienteId, EstadoCita estado, LocalDateTime desde);

    long countByCodigoStartingWith(String prefijo);

    boolean existsByCodigoMuestra(String codigo);

    long countByEstado(EstadoCita estado);

    @Query("select c.pacienteId, count(c) from Cita c where c.pacienteId in :ids group by c.pacienteId")
    List<Object[]> contarPorPaciente(@Param("ids") Collection<Long> ids);

    List<Cita> findByFechaHoraBetweenAndModalidadAndEstadoNot(LocalDateTime desde, LocalDateTime hasta, Modalidad modalidad, EstadoCita estado);

    /** Candado de PostgreSQL dentro de la transacción: dos reservas no toman el último cupo a la vez. */
    @Query(value = "SELECT count(*) FROM (SELECT pg_advisory_xact_lock(:k)) x", nativeQuery = true)
    long bloquear(@Param("k") long clave);
}
