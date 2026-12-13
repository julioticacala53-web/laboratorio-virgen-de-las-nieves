package com.ejemplo.mspago.repository;

import com.ejemplo.mspago.entity.Pago;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Collection;
import java.util.List;
import java.util.Optional;

public interface PagoRepository extends JpaRepository<Pago, Long> {

    Optional<Pago> findByCitaId(Long citaId);

    List<Pago> findByCitaIdIn(Collection<Long> citaIds);

    List<Pago> findByEstadoOrderByReportadoEnAsc(Pago.Estado estado);

    long countByEstado(Pago.Estado estado);

    boolean existsByOperacion(String operacion);
}
