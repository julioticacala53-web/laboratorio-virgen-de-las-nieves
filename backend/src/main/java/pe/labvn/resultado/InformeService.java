package pe.labvn.resultado;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.labvn.auditoria.AuditoriaService;
import pe.labvn.usuario.Usuario;

/** Descarga del informe en PDF con el mismo control de acceso que la vista en pantalla. */
@Service
@RequiredArgsConstructor
public class InformeService {
    private final ResultadoService resultados;
    private final PdfService pdf;
    private final AuditoriaService auditoria;

    @Transactional(readOnly = true)
    public ResponseEntity<byte[]> pdf(Long citaId, Usuario quien) {
        Resultado r = resultados.accesible(citaId, quien);
        var inf = resultados.armar(r);
        auditoria.registrar(quien, "PDF_DESCARGADO", inf.codigo());
        return Descargas.pdf(pdf.generar(inf), "Resultado-" + inf.codigo() + ".pdf");
    }
}
