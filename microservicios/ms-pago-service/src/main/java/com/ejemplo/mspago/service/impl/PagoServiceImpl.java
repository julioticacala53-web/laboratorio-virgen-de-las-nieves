package com.ejemplo.mspago.service.impl;

import com.ejemplo.mspago.comun.Auditar;
import com.ejemplo.mspago.comun.CorreoService;
import com.ejemplo.mspago.comun.Imagenes;
import com.ejemplo.mspago.comun.SesionUsuario;
import com.ejemplo.mspago.dto.PagoDto;
import com.ejemplo.mspago.dto.PagoDtos.CobroSede;
import com.ejemplo.mspago.dto.PagoDtos.PagoNuevo;
import com.ejemplo.mspago.entity.Comprobante;
import com.ejemplo.mspago.entity.Pago;
import com.ejemplo.mspago.feign.CitaFeign;
import com.ejemplo.mspago.repository.ComprobanteRepository;
import com.ejemplo.mspago.repository.PagoRepository;
import com.ejemplo.mspago.service.ConfiguracionService;
import com.ejemplo.mspago.service.PagoService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

import java.time.LocalDateTime;
import java.util.*;
import java.util.function.Function;
import java.util.stream.Collectors;

/**
 * Pago en línea con Yape, Plin o transferencia bancaria: el paciente paga por su cuenta y reporta el número
 * de operación; el personal lo confirma contra las notificaciones del laboratorio. Un número de operación no se
 * puede usar dos veces.
 * Los datos de la cita (dueño, estado, código, correo) se piden a ms-cita-service por OpenFeign.
 */
@Service
@RequiredArgsConstructor
public class PagoServiceImpl implements PagoService {

    private final PagoRepository pagoRepository;
    private final ComprobanteRepository comprobanteRepository;
    private final CitaFeign citaFeign;
    private final ConfiguracionService config;
    private final Auditar auditoria;
    private final CorreoService correo;

    @Override
    @Transactional
    public Map<String, Object> reportar(SesionUsuario paciente, Long citaId, String metodo, String operacion, String celular, String banco, MultipartFile captura) {
        Pago.Metodo m;
        try { m = Pago.Metodo.valueOf(metodo == null ? "" : metodo.toUpperCase()); } catch (IllegalArgumentException e) { m = null; }
        if (m == null || !Pago.EN_LINEA.contains(m)) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Elige Yape, Plin o transferencia");
        Map<String, Object> c = citaFeign.buscar(citaId);
        if (!paciente.id().equals(numero(c.get("pacienteId")))) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Cita no encontrada");
        if ("CANCELADA".equals(c.get("estado"))) throw new ResponseStatusException(HttpStatus.CONFLICT, "La cita está cancelada");
        if (!disponible(m)) throw new ResponseStatusException(HttpStatus.CONFLICT, "El pago con " + nombre(m) + " no está disponible por ahora. Elige otro método o paga en la sede.");
        Pago p = buscar(citaId);
        if (p.getEstado() == Pago.Estado.CONFIRMADO) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este pago ya fue confirmado");
        String op = operacion == null ? "" : operacion.replaceAll("[\\s-]", "").toUpperCase();
        String bancoOrigen = null;
        if (m == Pago.Metodo.TRANSFERENCIA) {
            if (!op.matches("^[0-9A-Z]{4,20}$")) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "El número de operación de la transferencia tiene entre 4 y 20 caracteres (lo ves en la constancia)");
            bancoOrigen = banco == null ? "" : banco.trim();
            if (bancoOrigen.isEmpty() || bancoOrigen.length() > 40) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Indica desde qué banco hiciste la transferencia");
            if (celular != null && !celular.isBlank() && !celular.matches("^9[0-9]{8}$")) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "El celular tiene 9 dígitos y empieza con 9");
        } else {
            if (!op.matches("^[0-9]{6,12}$")) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "El número de operación tiene entre 6 y 12 dígitos (lo ves en el detalle del " + nombre(m) + ")");
            if (celular == null || !celular.matches("^9[0-9]{8}$")) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Escribe el celular desde el que pagaste con " + nombre(m) + " (9 dígitos)");
        }
        if (!op.equals(p.getOperacion()) && pagoRepository.existsByOperacion(op))
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Ese número de operación ya fue registrado");
        byte[] img = captura == null || captura.isEmpty() ? null : Imagenes.limpiar(captura);

        p.setMetodo(m);
        p.setOperacion(op);
        p.setCelularPagador(celular == null || celular.isBlank() ? null : celular);
        p.setBancoOrigen(bancoOrigen);
        p.setEstado(Pago.Estado.POR_CONFIRMAR);
        p.setReportadoEn(LocalDateTime.now());
        p.setMotivoRechazo(null);
        p.setComprobanteTipo(img == null ? null : "image/png");
        pagoRepository.save(p);
        comprobanteRepository.deleteById(p.getId());
        if (img != null) {
            Comprobante cp = new Comprobante();
            cp.setPagoId(p.getId());
            cp.setImagen(img);
            comprobanteRepository.save(cp);
        }
        auditoria.registrar(paciente, "PAGO_REPORTADO", c.get("codigo") + " · " + nombre(m) + " op. " + op + " · S/ " + p.getMonto());
        return conPago(c, p);
    }

    @Override
    @Transactional(readOnly = true)
    public List<Map<String, Object>> porConfirmar() {
        List<Pago> lista = pagoRepository.findByEstadoOrderByReportadoEnAsc(Pago.Estado.POR_CONFIRMAR);
        if (lista.isEmpty()) return List.of();
        Map<Long, Map<String, Object>> citas = citaFeign.buscarVarias(lista.stream().map(Pago::getCitaId).toList()).stream()
                .collect(Collectors.toMap(c -> numero(c.get("id")), Function.identity(), (a, b) -> a));
        return lista.stream().filter(p -> citas.containsKey(p.getCitaId())).map(p -> conPago(citas.get(p.getCitaId()), p)).toList();
    }

    @Override
    @Transactional(readOnly = true)
    public Optional<byte[]> comprobante(Long citaId) {
        return pagoRepository.findByCitaId(citaId).flatMap(p -> comprobanteRepository.findById(p.getId())).map(Comprobante::getImagen);
    }

    @Override
    @Transactional
    public Map<String, Object> revisar(Long citaId, boolean aprobar, String motivo, SesionUsuario quien) {
        Pago p = pagoRepository.findByCitaId(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Pago no encontrado"));
        if (p.getEstado() != Pago.Estado.POR_CONFIRMAR) throw new ResponseStatusException(HttpStatus.CONFLICT, "Este pago no está pendiente de revisión");
        if (!aprobar && (motivo == null || motivo.isBlank())) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Indica el motivo del rechazo");
        Map<String, Object> c = citaFeign.buscar(citaId);
        String codigo = String.valueOf(c.get("codigo"));
        p.setEstado(aprobar ? Pago.Estado.CONFIRMADO : Pago.Estado.RECHAZADO);
        p.setRevisadoPor(quien.nombre());
        p.setRevisadoEn(LocalDateTime.now());
        p.setMotivoRechazo(aprobar ? null : motivo.trim());
        auditoria.registrar(quien, aprobar ? "PAGO_CONFIRMADO" : "PAGO_RECHAZADO", codigo + " · op. " + p.getOperacion() + (aprobar ? "" : " · " + motivo));
        String email = String.valueOf(c.get("pacienteEmail")), nombres = String.valueOf(c.get("pacienteNombres"));
        if (aprobar) {
            correo.enviar(email, "Pago confirmado " + codigo, "Recibimos tu pago", "Hola, " + nombres + ":",
                    new String[]{"Confirmamos tu pago con " + nombre(p.getMetodo()) + " de S/ " + p.getMonto() + " para la cita " + codigo + " (operación " + p.getOperacion() + ").",
                            "Solo te falta asistir a tu cita. ¡Te esperamos!"}, "Ver mi cita", correo.url("/paciente"), null);
        } else {
            correo.enviar(email, "Revisa tu pago " + codigo, "No pudimos confirmar tu pago", "Hola, " + nombres + ":",
                    new String[]{"No encontramos el pago con " + nombre(p.getMetodo()) + " (operación " + p.getOperacion() + ") por S/ " + p.getMonto() + ".", "Motivo: " + motivo.trim(),
                            "Puedes volver a registrar el número de operación correcto o pagar en la sede."}, "Revisar mi pago", correo.url("/paciente"), null);
        }
        return conPago(c, p);
    }

    // ===================== Para ms-cita-service =====================

    @Override
    @Transactional
    public PagoDto crear(PagoNuevo req) {
        if (pagoRepository.findByCitaId(req.citaId()).isPresent()) throw new ResponseStatusException(HttpStatus.CONFLICT, "La cita ya tiene un pago");
        Pago p = new Pago();
        p.setCitaId(req.citaId());
        p.setMetodo(Pago.Metodo.valueOf(req.metodo()));
        p.setMonto(req.monto());
        return PagoDto.of(pagoRepository.save(p));
    }

    @Override
    @Transactional(readOnly = true)
    public List<PagoDto> deCitas(Collection<Long> citaIds) {
        return citaIds.isEmpty() ? List.of() : pagoRepository.findByCitaIdIn(citaIds).stream().map(PagoDto::of).toList();
    }

    @Override
    @Transactional
    public PagoDto cobrarEnSede(Long citaId, CobroSede cobro) {
        Pago p = buscar(citaId);
        if (p.getEstado() == Pago.Estado.CONFIRMADO) return PagoDto.of(p);
        p.setMetodo(Pago.Metodo.SEDE);
        p.setEstado(Pago.Estado.CONFIRMADO);
        p.setRevisadoPor(cobro.usuarioNombre());
        p.setRevisadoEn(LocalDateTime.now());
        auditoria.registrar(cobro.usuarioId(), cobro.usuarioEmail(), "PAGO_COBRADO_SEDE", cobro.codigoCita() + " · S/ " + p.getMonto());
        return PagoDto.of(p);
    }

    @Override
    @Transactional(readOnly = true)
    public long contarPorConfirmar() {
        return pagoRepository.countByEstado(Pago.Estado.POR_CONFIRMAR);
    }

    // ===================== Ayudas =====================

    /** El método está configurado por el administrador. */
    private boolean disponible(Pago.Metodo m) {
        return switch (m) {
            case YAPE -> config.billetera("yape").numero() != null;
            case PLIN -> config.billetera("plin").numero() != null;
            case TRANSFERENCIA -> config.transferencia() != null;
            case SEDE -> true;
        };
    }

    static String nombre(Pago.Metodo m) {
        return switch (m) {
            case YAPE -> "Yape";
            case PLIN -> "Plin";
            case TRANSFERENCIA -> "transferencia bancaria";
            case SEDE -> "pago en sede";
        };
    }

    private Pago buscar(Long citaId) {
        return pagoRepository.findByCitaId(citaId).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Pago no encontrado"));
    }

    /** La cita tal como la devolvió ms-cita-service, con el pago actualizado. */
    private static Map<String, Object> conPago(Map<String, Object> cita, Pago p) {
        Map<String, Object> r = new LinkedHashMap<>(cita);
        r.put("pago", PagoDto.of(p));
        return r;
    }

    private static Long numero(Object o) {
        return o instanceof Number n ? n.longValue() : null;
    }
}
