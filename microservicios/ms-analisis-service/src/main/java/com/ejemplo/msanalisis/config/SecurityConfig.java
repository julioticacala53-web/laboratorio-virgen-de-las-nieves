package com.ejemplo.msanalisis.config;

import jakarta.servlet.DispatcherType;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.www.BasicAuthenticationFilter;

/** Permisos por ruta de ms-analisis-service (la base común está en SeguridadComun). */
@Configuration
public class SecurityConfig {

    @Bean
    SecurityFilterChain filterChain(HttpSecurity http, JwtDecoder decoder, @Value("${app.interno.clave}") String clave, SesionVigente sesiones) throws Exception {
        SeguridadComun.base(http, decoder, clave, sesiones)
                .addFilterBefore(new LimiteFilter(), BasicAuthenticationFilter.class)
                .authorizeHttpRequests(a -> a
                .dispatcherTypeMatchers(DispatcherType.ERROR, DispatcherType.FORWARD).permitAll()
                .requestMatchers("/doc/**", "/v3/api-docs/**", "/interno/**").permitAll()
                .requestMatchers(HttpMethod.GET, "/api/analisis/**").permitAll()
                .requestMatchers(HttpMethod.POST, "/api/chat").permitAll()
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().denyAll());
        return http.build();
    }
}
