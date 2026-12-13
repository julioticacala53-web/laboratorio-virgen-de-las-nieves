package com.ejemplo.msanalisis.repository;

import com.ejemplo.msanalisis.entity.Analisis;

import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface AnalisisRepository extends JpaRepository<Analisis, Long> {
    List<Analisis> findByActivoTrueOrderByIdAsc();
    List<Analisis> findAllByOrderByIdAsc();
    Optional<Analisis> findByCodigo(String codigo);
    boolean existsByCodigo(String codigo);
}
