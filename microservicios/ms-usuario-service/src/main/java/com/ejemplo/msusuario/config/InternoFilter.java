package com.ejemplo.msusuario.config;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

/** Las rutas /interno/** solo responden si la petición trae la clave que comparten los microservicios. */
public class InternoFilter extends OncePerRequestFilter {

    private final String clave;

    public InternoFilter(String clave) {
        if (clave == null || clave.length() < 16)
            throw new IllegalStateException("Falta CLAVE_INTERNA (mínimo 16 caracteres) para proteger las rutas /interno/**");
        this.clave = clave;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest req) {
        return !req.getRequestURI().startsWith("/interno/");
    }

    @Override
    protected void doFilterInternal(HttpServletRequest req, HttpServletResponse res, FilterChain chain) throws ServletException, IOException {
        if (!clave.equals(req.getHeader(FeignConfig.CABECERA))) {
            res.sendError(HttpServletResponse.SC_FORBIDDEN);
            return;
        }
        chain.doFilter(req, res);
    }
}
