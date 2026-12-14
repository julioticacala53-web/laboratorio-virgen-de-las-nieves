package com.ejemplo.mscita.config;

import jakarta.servlet.DispatcherType;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.web.SecurityFilterChain;

/** Permisos por ruta de ms-analisis-service (la base común está en SeguridadComun). */
@Configuration
public class SecurityConfig {

    @Bean
    SecurityFilterChain filterChain(HttpSecurity http, JwtDecoder decoder, @Value("${app.interno.clave}") String clave, SesionVigente sesiones) throws Exception {
        SeguridadComun.base(http, decoder, clave, sesiones).authorizeHttpRequests(a -> a
                .dispatcherTypeMatchers(DispatcherType.ERROR, DispatcherType.FORWARD).permitAll()
                .requestMatchers("/doc/**", "/v3/api-docs/**", "/interno/**").permitAll()
                .requestMatchers(HttpMethod.GET, "/api/disponibilidad").permitAll()
                .requestMatchers("/api/paciente/**").hasRole("PACIENTE")
                .requestMatchers("/api/personal/**").hasAnyRole("PERSONAL", "ADMIN")
                .anyRequest().denyAll());
        return http.build();
    }
}
