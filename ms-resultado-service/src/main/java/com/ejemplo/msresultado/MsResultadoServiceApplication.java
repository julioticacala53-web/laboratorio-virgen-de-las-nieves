package com.ejemplo.msresultado;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication
@EnableFeignClients
@OpenAPIDefinition(info = @Info(title = "API Resultado", version = "1.0",
        description = "Microservicio de resultados, validación, informe PDF y verificación pública"))
public class MsResultadoServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(MsResultadoServiceApplication.class, args);
    }
}
