package com.ejemplo.msusuario.service;

import com.ejemplo.msusuario.entity.TokenCuenta;
import com.ejemplo.msusuario.repository.TokenCuentaRepository;
import com.ejemplo.msusuario.entity.Usuario;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.LocalDateTime;
import java.util.Base64;
import java.util.HexFormat;

/** Enlaces de un solo uso: 256 bits aleatorios; en la base solo queda su SHA-256. */
@Service
@RequiredArgsConstructor
public class TokenService {

    private static final SecureRandom RANDOM = new SecureRandom();
    private final TokenCuentaRepository tokens;

    public static Duration vigencia(TokenCuenta.Tipo tipo) {
        return switch (tipo) {
            case VERIFICAR -> Duration.ofHours(24);
            case RESTABLECER -> Duration.ofMinutes(30);
            case INVITACION -> Duration.ofHours(72);
        };
    }

    /**
     * Crea un token nuevo. Devuelve el valor en claro (solo va en el correo).
     * Los enlaces para restablecer o activar una contraseña anulan los anteriores; los de confirmar el correo no:
     * si el paciente pidió varios, cualquiera de ellos sirve mientras no venza (antes, abrir uno viejo fallaba).
     */
    @Transactional
    public String emitir(Usuario u, TokenCuenta.Tipo tipo) {
        LocalDateTime ahora = LocalDateTime.now();
        if (tipo != TokenCuenta.Tipo.VERIFICAR) tokens.anularPendientes(u, tipo, ahora);
        byte[] b = new byte[32];
        RANDOM.nextBytes(b);
        String valor = Base64.getUrlEncoder().withoutPadding().encodeToString(b);
        TokenCuenta t = new TokenCuenta();
        t.setUsuario(u);
        t.setTipo(tipo);
        t.setHash(sha256(valor));
        t.setExpiraEn(ahora.plus(vigencia(tipo)));
        tokens.save(t);
        return valor;
    }

    /** Cuántos enlaces de ese tipo se pidieron en la última hora (para no inundar el correo). */
    public long recientes(Usuario u, TokenCuenta.Tipo tipo) {
        return tokens.countByUsuarioAndTipoAndCreadoEnAfter(u, tipo, LocalDateTime.now().minusHours(1));
    }

    /** Valida y consume el token. Lanza 400 si no existe, ya se usó o venció. */
    @Transactional
    public Usuario consumir(String valor, TokenCuenta.Tipo... tipos) {
        if (valor == null || valor.length() < 20 || valor.length() > 100) throw invalido();
        TokenCuenta t = tokens.findByHash(sha256(valor)).orElseThrow(TokenService::invalido);
        boolean tipoOk = false;
        for (TokenCuenta.Tipo x : tipos) tipoOk |= t.getTipo() == x;
        if (!tipoOk || t.getUsadoEn() != null || t.getExpiraEn().isBefore(LocalDateTime.now())) throw invalido();
        t.setUsadoEn(LocalDateTime.now());
        return t.getUsuario();
    }

    public static String sha256(String s) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    private static ResponseStatusException invalido() {
        return new ResponseStatusException(HttpStatus.BAD_REQUEST, "El enlace no es válido o ya venció. Solicita uno nuevo.");
    }
}
