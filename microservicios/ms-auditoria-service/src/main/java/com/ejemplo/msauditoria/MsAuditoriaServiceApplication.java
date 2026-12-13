package com.ejemplo.msauditoria;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication
@EnableFeignClients
@OpenAPIDefinition(info = @Info(title = "API Auditoría", version = "1.0",
        description = "Microservicio de la bitácora inmutable con hash encadenado"))
public class MsAuditoriaServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(MsAuditoriaServiceApplication.class, args);
    }
}
