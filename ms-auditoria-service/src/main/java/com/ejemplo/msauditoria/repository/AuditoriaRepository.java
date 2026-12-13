package com.ejemplo.msauditoria.repository;

import com.ejemplo.msauditoria.entity.Auditoria;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface AuditoriaRepository extends JpaRepository<Auditoria, Long> {

    @Query("""
            select a from Auditoria a where (:accion = '' or a.accion = :accion)
              and (:q = '' or lower(coalesce(a.usuarioEmail, '')) like concat('%', :q, '%') or lower(coalesce(a.detalle, '')) like concat('%', :q, '%'))
            order by a.id desc""")
    Page<Auditoria> buscar(@Param("accion") String accion, @Param("q") String q, Pageable p);
}
