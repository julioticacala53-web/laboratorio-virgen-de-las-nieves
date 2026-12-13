package com.ejemplo.mscita;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication
@EnableFeignClients
@OpenAPIDefinition(info = @Info(title = "API Cita", version = "1.0",
        description = "Microservicio de citas y recorrido de la muestra"))
public class MsCitaServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(MsCitaServiceApplication.class, args);
    }
}
