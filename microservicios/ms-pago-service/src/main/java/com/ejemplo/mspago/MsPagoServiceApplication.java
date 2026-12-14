package com.ejemplo.mspago;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.openfeign.EnableFeignClients;

@SpringBootApplication
@EnableFeignClients
@OpenAPIDefinition(info = @Info(title = "API Pago", version = "1.0",
        description = "Microservicio de pagos (Yape, Plin, transferencia y sede) y datos de cobro del laboratorio"))
public class MsPagoServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(MsPagoServiceApplication.class, args);
    }
}
