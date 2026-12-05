package pe.labvn.auditoria;

import jakarta.persistence.*;
import lombok.Getter;
import org.hibernate.annotations.Immutable;

import java.time.LocalDateTime;

/** Solo lectura desde Java; las filas se insertan con SQL para que la base calcule el hash. */
@Entity
@Immutable
@Table(name = "auditoria")
@Getter
public class Auditoria {
    @Id private Long id;
    private LocalDateTime fecha;
    @Column(name = "usuario_id") private Long usuarioId;
    @Column(name = "usuario_email") private String usuarioEmail;
    private String accion;
    private String detalle;
    private String ip;
    private String hash;
}
