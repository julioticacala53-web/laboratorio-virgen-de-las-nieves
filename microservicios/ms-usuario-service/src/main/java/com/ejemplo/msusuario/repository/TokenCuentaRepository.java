package com.ejemplo.msusuario.repository;

import com.ejemplo.msusuario.entity.TokenCuenta;
import com.ejemplo.msusuario.entity.Usuario;

import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;

import java.time.LocalDateTime;
import java.util.Optional;

public interface TokenCuentaRepository extends JpaRepository<TokenCuenta, Long> {
    @EntityGraph(attributePaths = "usuario")
    Optional<TokenCuenta> findByHash(String hash);

    long countByUsuarioAndTipoAndCreadoEnAfter(Usuario u, TokenCuenta.Tipo tipo, LocalDateTime desde);

    /** Al emitir un enlace nuevo, los anteriores del mismo tipo dejan de servir. */
    @Modifying
    @Query("update TokenCuenta t set t.usadoEn = :ahora where t.usuario = :u and t.tipo = :tipo and t.usadoEn is null")
    void anularPendientes(Usuario u, TokenCuenta.Tipo tipo, LocalDateTime ahora);
}
