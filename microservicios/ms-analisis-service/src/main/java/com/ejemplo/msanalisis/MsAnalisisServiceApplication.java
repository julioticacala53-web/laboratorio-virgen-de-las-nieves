package com.ejemplo.msanalisis;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication
@EnableFeignClients
@OpenAPIDefinition(info = @Info(title = "API Análisis", version = "1.0",
        description = "Microservicio del catálogo de análisis clínicos, sus parámetros y el chat de consultas"))
public class MsAnalisisServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(MsAnalisisServiceApplication.class, args);
    }
}
