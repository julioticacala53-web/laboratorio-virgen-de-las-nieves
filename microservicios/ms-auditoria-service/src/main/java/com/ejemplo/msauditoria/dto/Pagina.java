package com.ejemplo.msauditoria.dto;

import org.springframework.data.domain.Page;

import java.util.List;

/** Página de resultados con un formato JSON estable. */
public record Pagina<T>(List<T> contenido, int pagina, int totalPaginas, long total) {
    public static <T> Pagina<T> of(Page<T> p) {
        return new Pagina<>(p.getContent(), p.getNumber(), p.getTotalPages(), p.getTotalElements());
    }
}
