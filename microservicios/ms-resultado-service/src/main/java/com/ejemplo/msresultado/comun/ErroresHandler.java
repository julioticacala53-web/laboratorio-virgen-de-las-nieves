package com.ejemplo.msresultado.comun;

import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import feign.FeignException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.multipart.MaxUploadSizeExceededException;
import org.springframework.web.multipart.support.MissingServletRequestPartException;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

import java.util.stream.Collectors;

/**
 * Errores en formato ProblemDetail con mensajes claros para el usuario.
 * Nunca se devuelven trazas, nombres de tablas ni detalles internos.
 */
@Slf4j
// Prioridad máxima: si no, el manejador de ProblemDetail de Spring Boot responde antes con mensajes genéricos en inglés.
@Order(Ordered.HIGHEST_PRECEDENCE)
@RestControllerAdvice
public class ErroresHandler {

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail validacion(MethodArgumentNotValidException ex) {
        String msg = ex.getBindingResult().getAllErrors().stream()
                .map(e -> e.getDefaultMessage() == null ? "Dato no válido" : e.getDefaultMessage())
                .distinct().collect(Collectors.joining(". "));
        return ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, msg);
    }

    @ExceptionHandler(ResponseStatusException.class)
    ProblemDetail estado(ResponseStatusException ex) {
        return ProblemDetail.forStatusAndDetail(ex.getStatusCode(), ex.getReason() == null ? "No se pudo completar la operación" : ex.getReason());
    }

    /** Error que devolvió otro microservicio por Feign: se reenvía su mensaje (4xx) o se avisa que no está disponible. */
    @ExceptionHandler(FeignException.class)
    ProblemDetail feign(FeignException ex) {
        ResponseStatusException r = Fallos.traducir(ex, "Un servicio del laboratorio");
        return ProblemDetail.forStatusAndDetail(r.getStatusCode(), r.getReason());
    }

    @ExceptionHandler({HttpMessageNotReadableException.class, MethodArgumentTypeMismatchException.class,
            MissingServletRequestParameterException.class, MissingServletRequestPartException.class})
    ProblemDetail ilegible(Exception ex) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, "Los datos enviados no son válidos");
    }

    @ExceptionHandler(MaxUploadSizeExceededException.class)
    ProblemDetail grande(MaxUploadSizeExceededException ex) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.PAYLOAD_TOO_LARGE, "El archivo pesa más de 2 MB");
    }

    @ExceptionHandler(DataIntegrityViolationException.class)
    ProblemDetail integridad(DataIntegrityViolationException ex) {
        log.warn("Restricción de base de datos: {}", ex.getMostSpecificCause().getMessage());
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, "La operación no se pudo guardar porque entra en conflicto con datos existentes");
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    ProblemDetail metodo(HttpRequestMethodNotSupportedException ex) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.METHOD_NOT_ALLOWED, "Operación no permitida");
    }

    @ExceptionHandler(NoResourceFoundException.class)
    ProblemDetail noExiste(NoResourceFoundException ex) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.NOT_FOUND, "No encontrado");
    }

    @ExceptionHandler(Exception.class)
    ProblemDetail inesperado(Exception ex) {
        // Errores propios de Spring MVC (formato no admitido, ruta inexistente…): se respeta su código 4xx.
        if (ex instanceof org.springframework.web.ErrorResponse er && er.getStatusCode().is4xxClientError())
            return ProblemDetail.forStatusAndDetail(er.getStatusCode(), switch (er.getStatusCode().value()) {
                case 404 -> "No encontrado";
                case 405 -> "Operación no permitida";
                case 406, 415 -> "Formato de datos no admitido";
                default -> "Los datos enviados no son válidos";
            });
        Throwable c = ex.getCause();
        if (c instanceof ResponseStatusException r) return estado(r);
        if (c instanceof FeignException f) return feign(f);
        log.error("Error inesperado", ex);
        return ProblemDetail.forStatusAndDetail(HttpStatus.INTERNAL_SERVER_ERROR, "Ocurrió un error inesperado. Inténtalo de nuevo en unos minutos.");
    }
}
