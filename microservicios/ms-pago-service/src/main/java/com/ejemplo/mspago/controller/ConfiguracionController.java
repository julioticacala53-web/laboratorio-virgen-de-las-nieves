package com.ejemplo.mspago.controller;

import com.ejemplo.mspago.comun.Auditar;
import com.ejemplo.mspago.comun.Imagenes;
import com.ejemplo.mspago.comun.UsuarioActual;
import com.ejemplo.mspago.dto.PagoDtos.Billetera;
import com.ejemplo.mspago.dto.PagoDtos.BilleteraReq;
import com.ejemplo.mspago.dto.PagoDtos.Transferencia;
import com.ejemplo.mspago.dto.PagoDtos.TransferenciaReq;
import com.ejemplo.mspago.service.ConfiguracionService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.LinkedHashMap;
import java.util.Map;

/** Datos de cobro que ve el paciente: Yape, Plin (número, titular y QR) y cuenta bancaria. Solo ADMIN. */
@RestController
@RequestMapping("/api/admin/configuracion")
@RequiredArgsConstructor
public class ConfiguracionController {

    private final ConfiguracionService config;
    private final Auditar auditoria;
    private final UsuarioActual actual;

    @GetMapping("/pagos")
    public Map<String, Object> todo() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("yape", config.billetera("yape"));
        m.put("plin", config.billetera("plin"));
        m.put("transferencia", config.transferencia());
        return m;
    }

    @PutMapping("/billetera/{tipo}")
    public Billetera guardar(@PathVariable String tipo, @Valid @RequestBody BilleteraReq r) {
        config.guardarBilletera(tipo, r.numero(), r.titular().trim());
        auditoria.registrar(actual.get(), tipo.toUpperCase() + "_CONFIGURADO", "Número ***" + r.numero().substring(6) + " · " + r.titular().trim());
        return config.billetera(tipo);
    }

    @PostMapping(value = "/billetera/{tipo}/qr", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void qr(@PathVariable String tipo, @RequestParam MultipartFile imagen) {
        config.guardarQr(tipo, Imagenes.limpiar(imagen));
        auditoria.registrar(actual.get(), tipo.toUpperCase() + "_QR_ACTUALIZADO", null);
    }

    @DeleteMapping("/billetera/{tipo}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void quitar(@PathVariable String tipo) {
        config.quitarBilletera(tipo);
        auditoria.registrar(actual.get(), tipo.toUpperCase() + "_DESACTIVADO", null);
    }

    @PutMapping("/transferencia")
    public Transferencia transferencia(@Valid @RequestBody TransferenciaReq r) {
        Transferencia t = new Transferencia(r.banco().trim(), r.titular().trim(), r.cuenta().trim(), r.cci().trim());
        config.guardarTransferencia(t);
        auditoria.registrar(actual.get(), "TRANSFERENCIA_CONFIGURADA", t.banco() + " · cuenta ***" + t.cuenta().substring(Math.max(0, t.cuenta().length() - 4)));
        return config.transferencia();
    }

    @DeleteMapping("/transferencia")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void quitarTransferencia() {
        config.quitarTransferencia();
        auditoria.registrar(actual.get(), "TRANSFERENCIA_DESACTIVADA", null);
    }
}
