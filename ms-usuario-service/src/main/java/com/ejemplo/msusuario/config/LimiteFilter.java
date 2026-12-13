package com.ejemplo.msusuario.config;


import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Límite de peticiones por IP para rutas sensibles (ingreso, registro, recuperación, chat, pagos).
 * Frena ataques de fuerza bruta y el envío masivo de correos.
 */
public class LimiteFilter extends OncePerRequestFilter {

    private record Regla(String prefijo, int maximo, long ventanaMs) {}

    private static final Regla[] REGLAS = {
            new Regla("/api/auth/login", 20, 60_000),
            new Regla("/api/auth/registro", 10, 600_000),
            new Regla("/api/auth/olvide", 5, 600_000),
            new Regla("/api/auth/reenviar", 5, 600_000),
            new Regla("/api/auth/", 20, 60_000),
            new Regla("/api/chat", 30, 60_000),
            new Regla("/api/paciente/pagos", 10, 60_000),
    };

    private final Map<String, Deque<Long>> hits = new ConcurrentHashMap<>();

    @Override
    protected boolean shouldNotFilter(HttpServletRequest req) {
        return !"POST".equals(req.getMethod());
    }

    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
        String uri = req.getRequestURI();
        for (Regla r : REGLAS) {
            if (!uri.startsWith(r.prefijo())) continue;
            String clave = r.prefijo() + "|" + req.getRemoteAddr();
            long ahora = System.currentTimeMillis();
            Deque<Long> q = hits.computeIfAbsent(clave, k -> new ArrayDeque<>());
            boolean excedido;
            synchronized (q) {
                while (!q.isEmpty() && ahora - q.peekFirst() > r.ventanaMs()) q.pollFirst();
                excedido = q.size() >= r.maximo();
                if (!excedido) q.addLast(ahora);
            }
            if (excedido) {
                res.setStatus(429);
                res.setHeader("Retry-After", String.valueOf(r.ventanaMs() / 1000));
                res.setContentType("application/problem+json;charset=UTF-8");
                res.getWriter().write("{\"status\":429,\"detail\":\"Demasiados intentos seguidos. Espera unos minutos y vuelve a intentarlo.\"}");
                return;
            }
            break;
        }
        if (hits.size() > 50_000) hits.clear(); // protección de memoria
        chain.doFilter(req, res);
    }
}
