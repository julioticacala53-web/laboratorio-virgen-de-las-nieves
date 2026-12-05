package pe.labvn.pago;

import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface PagoRepository extends JpaRepository<Pago, Long> {
    Optional<Pago> findByCitaId(Long citaId);
    boolean existsByOperacion(String operacion);

    @EntityGraph(attributePaths = {"cita", "cita.paciente", "cita.analisis"})
    List<Pago> findByEstadoInOrderByReportadoEnAsc(Collection<Pago.Estado> estados);
}
