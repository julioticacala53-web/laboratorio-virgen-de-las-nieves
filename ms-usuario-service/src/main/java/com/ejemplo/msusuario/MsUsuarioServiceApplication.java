package com.ejemplo.msusuario;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication
@EnableFeignClients
@OpenAPIDefinition(info = @Info(title = "API Usuario", version = "1.0",
        description = "Microservicio de usuarios: registro, ingreso, cuentas y personal del laboratorio"))
public class MsUsuarioServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(MsUsuarioServiceApplication.class, args);
    }
}
