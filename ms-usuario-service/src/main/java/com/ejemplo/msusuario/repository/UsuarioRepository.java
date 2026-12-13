package com.ejemplo.msusuario.repository;

import com.ejemplo.msusuario.entity.Rol;
import com.ejemplo.msusuario.entity.Usuario;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface UsuarioRepository extends JpaRepository<Usuario, Long> {
    Optional<Usuario> findByEmail(String email);
    boolean existsByEmail(String email);
    boolean existsByDni(String dni);
    boolean existsByCmp(String cmp);
    Optional<Usuario> findByDni(String dni);
    boolean existsByRol(Rol rol);
    long countByRol(Rol rol);
    List<Usuario> findByRolAndActivoTrueOrderByApellidosAsc(Rol rol);

    @Query("""
            select u from Usuario u where u.rol in :roles and (:q = '' or lower(concat(u.nombres, ' ', u.apellidos)) like concat('%', :q, '%')
              or u.dni like concat('%', :q, '%') or u.email like concat('%', :q, '%') or u.cmp like concat('%', :q, '%'))
            order by u.creadoEn desc""")
    List<Usuario> buscar(@Param("roles") List<Rol> roles, @Param("q") String q);
}
