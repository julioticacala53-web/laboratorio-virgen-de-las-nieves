package com.ejemplo.mspago.config;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import java.util.List;

/**
 * Hibernate (ddl-auto: update) crea la columna pago.metodo como ENUM de MySQL y no la amplía cuando
 * se agregan valores. Al arrancar, si a la columna le faltan PLIN o TRANSFERENCIA, se amplía.
 * No borra ni cambia datos: solo agrega valores permitidos.
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class MigracionMetodoPago implements ApplicationRunner {

    private final JdbcTemplate jdbc;

    @Override
    public void run(ApplicationArguments args) {
        try {
            List<String> tipo = jdbc.queryForList("""
                    SELECT COLUMN_TYPE FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'pago' AND COLUMN_NAME = 'metodo'""", String.class);
            if (tipo.isEmpty() || (tipo.get(0).contains("'PLIN'") && tipo.get(0).contains("'TRANSFERENCIA'"))) return;
            jdbc.execute("ALTER TABLE pago MODIFY metodo ENUM('SEDE','YAPE','PLIN','TRANSFERENCIA') NOT NULL");
            log.info("Columna pago.metodo ampliada con PLIN y TRANSFERENCIA");
        } catch (Exception e) {
            log.warn("No se pudo revisar la columna pago.metodo: {}", e.getMessage());
        }
    }
}
