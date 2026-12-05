package pe.labvn.admin;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.common.Imagenes;
import pe.labvn.common.UsuarioActual;
import pe.labvn.pago.ConfiguracionService;

/** Datos de cobro con Yape (número, titular y QR que se muestran al paciente). */
@RestController
@RequestMapping("/api/admin/configuracion")
@RequiredArgsConstructor
public class ConfiguracionController {

    private final ConfiguracionService config;
    private final AuditoriaService auditoria;
    private final UsuarioActual actual;

    public record YapeReq(@NotBlank @Pattern(regexp = "^9[0-9]{8}$", message = "El número de Yape tiene 9 dígitos y empieza con 9") String numero,
                          @NotBlank @Size(max = 80) @Pattern(regexp = "^[\\p{L}' .-]{3,80}$", message = "Escribe el nombre del titular como aparece en Yape") String titular) {}

    @GetMapping("/yape")
    public ConfiguracionService.Yape yape() {
        return config.yape();
    }

    @PutMapping("/yape")
    public ConfiguracionService.Yape guardar(@Valid @RequestBody YapeReq r) {
        config.guardarYape(r.numero(), r.titular().trim());
        auditoria.registrar(actual.get(), "YAPE_CONFIGURADO", "Número ***" + r.numero().substring(6) + " · " + r.titular().trim());
        return config.yape();
    }

    @PostMapping(value = "/yape-qr", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void qr(@RequestParam MultipartFile imagen) {
        config.guardarQr(Imagenes.limpiar(imagen));
        auditoria.registrar(actual.get(), "YAPE_QR_ACTUALIZADO", null);
    }
}
