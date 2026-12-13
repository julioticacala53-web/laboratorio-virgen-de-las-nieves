package com.ejemplo.msauditoria.config;

import feign.RequestInterceptor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableAsync;

/** Toda llamada Feign a otro microservicio lleva la clave interna (la revisa SeguridadComun.InternoFilter). */
@Configuration
@EnableAsync
public class FeignConfig {

    public static final String CABECERA = "X-Clave-Interna";

    @Bean
    RequestInterceptor claveInterna(@Value("${app.interno.clave}") String clave) {
        return t -> t.header(CABECERA, clave);
    }
}
