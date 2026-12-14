package com.ejemplo.msanalisis.controller;

import com.ejemplo.msanalisis.entity.Analisis;
import com.ejemplo.msanalisis.feign.PagoFeign;
import com.ejemplo.msanalisis.repository.AnalisisRepository;
import com.ejemplo.msanalisis.service.impl.AnalisisServiceImpl;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.RequiredArgsConstructor;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.util.*;
import java.util.stream.Collectors;

/**
 * RF-08 · Chat de consulta rápida: horarios, preparación, precios y trámites.
 * Funciona con reglas y con el catálogo real de la base de datos. Por diseño NO interpreta resultados
 * ni da diagnósticos (exclusión explícita del acta del proyecto).
 */
@RestController
@RequestMapping("/api/chat")
@RequiredArgsConstructor
public class ChatController {

    private final AnalisisRepository analisis;
    private final PagoFeign pagoFeign;     // datos de Yape (ms-pago-service)

    static final BigDecimal RECARGO_DOMICILIO = new BigDecimal("15.00");

    public record Pregunta(@NotBlank @Size(max = 300) String mensaje) {}
    public record Enlace(String texto, String ruta) {}
    public record Respuesta(String respuesta, List<String> sugerencias, List<Enlace> enlaces) {}

    private static final List<String> SUGERENCIAS = List.of("¿Cuál es el horario?", "¿Cuánto cuesta el hemograma?",
            "¿Necesito ayuno para la glucosa?", "¿Cómo puedo pagar?", "¿Cómo veo mis resultados?");

    /** Sinónimos frecuentes → código del análisis. */
    private static final Map<String, String> ALIAS = Map.ofEntries(
            Map.entry("hemograma", "HEMO"), Map.entry("sangre completa", "HEMO"), Map.entry("hemoglobina", "HEMO"), Map.entry("anemia", "HEMO"),
            Map.entry("glucosa", "GLU"), Map.entry("azucar", "GLU"), Map.entry("diabetes", "GLU"),
            Map.entry("colesterol", "LIP"), Map.entry("trigliceridos", "LIP"), Map.entry("lipidico", "LIP"), Map.entry("lipidos", "LIP"),
            Map.entry("orina", "ORI"), Map.entry("tiroides", "TIR"), Map.entry("tsh", "TIR"), Map.entry("tiroideo", "TIR"),
            Map.entry("glicosilada", "HBA"), Map.entry("hba1c", "HBA"), Map.entry("hepatico", "HEP"), Map.entry("higado", "HEP"),
            Map.entry("transaminasas", "HEP"), Map.entry("pcr", "PCR"), Map.entry("proteina c", "PCR"), Map.entry("grupo sanguineo", "GRP"),
            Map.entry("factor rh", "GRP"), Map.entry("parasit", "PAR"), Map.entry("heces", "PAR"), Map.entry("embarazo", "HCG"),
            Map.entry("hcg", "HCG"), Map.entry("urocultivo", "URO"), Map.entry("cultivo", "URO"));

    private static final List<String> CLINICO = List.of("significa", "interpret", "es grave", "es normal mi", "salio alto", "salio bajo",
            "salio elevado", "me salio", "diagnost", "tengo diabetes", "tengo anemia", "que enfermedad", "sintoma", "medicament",
            "tratamiento", "que debo tomar", "dosis", "pastilla", "estoy enfermo", "es peligroso", "que tengo", "mis valores");

    @PostMapping
    @Transactional(readOnly = true)
    public Respuesta responder(@Valid @RequestBody Pregunta p) {
        String t = " " + AnalisisServiceImpl.normalizar(p.mensaje()).replaceAll("[^a-z0-9ñ ]", " ").replaceAll("\\s+", " ") + " ";

        if (contiene(t, "emergencia", "dolor de pecho", "no puedo respirar", "desmay", "sangrado fuerte"))
            return r("Si es una emergencia, llama al SAMU 106 o acude al servicio de emergencia más cercano. Este chat no atiende urgencias.");

        if (contiene(t, CLINICO.toArray(String[]::new)))
            return new Respuesta("Lo siento, no puedo interpretar resultados ni dar diagnósticos u opiniones médicas. "
                    + "Tu médico tratante es quien debe revisarlos. Si tu médico está registrado en el portal, el laboratorio puede asignarle tu caso para que lo vea en línea.",
                    List.of("¿Cómo veo mis resultados?", "¿Cuándo están listos?"), List.of(new Enlace("Ver mis resultados", "/ingresar")));

        List<Analisis> menciones = mencionados(t);
        boolean precio = contiene(t, "precio", "cuesta", "costo", "cuanto", "vale", "tarifa", "cobran");
        boolean prep = contiene(t, "ayuno", "ayunas", "preparacion", "preparar", "comer", "desayun", "agua", "requisito", "necesito para");
        boolean entrega = contiene(t, "demora", "cuando esta", "cuando estan", "listo", "entrega", "tarda", "tiempo");

        if (!menciones.isEmpty() && (precio || prep || entrega || menciones.size() <= 3)) {
            String txt = menciones.stream().limit(4).map(a -> {
                StringBuilder sb = new StringBuilder("• ").append(a.getNombre()).append(": ");
                List<String> partes = new ArrayList<>();
                if (precio || (!prep && !entrega)) partes.add("S/ " + a.getPrecio().stripTrailingZeros().toPlainString());
                if (prep || (!precio && !entrega)) partes.add(a.getPreparacion().toLowerCase());
                if (entrega || (!precio && !prep)) partes.add("resultados: " + a.getEntrega().toLowerCase());
                if (a.isRequiereOrden()) partes.add("requiere orden médica");
                return sb.append(String.join(" · ", partes)).toString();
            }).collect(Collectors.joining("\n"));
            return new Respuesta(txt, List.of("¿Cuál es el horario?", "¿Hacen toma a domicilio?"),
                    List.of(new Enlace("Reservar " + menciones.get(0).getNombre(), "/cita?a=" + menciones.get(0).getId())));
        }

        if (contiene(t, "horario", "hora", "atienden", "abren", "cierran", "sabado", "domingo", "feriado"))
            return new Respuesta("Atendemos de lunes a viernes de 7:00 a 19:00 y los sábados de 7:00 a 13:00. "
                    + "La toma de muestras es de lunes a sábado de 7:00 a 11:00 (reservando, cada 30 minutos). Domingos no atendemos.",
                    List.of("¿Dónde están ubicados?", "¿Cómo reservo una cita?"), List.of(new Enlace("Reservar cita", "/cita")));
        if (contiene(t, "donde", "direccion", "ubica", "llegar", "sede", "local", "mapa"))
            return new Respuesta("Nuestra sede principal está en Av. Circunvalación 245, primer piso. Teléfonos: (051) 32 1450 · 951 204 880.",
                    List.of("¿Cuál es el horario?"), List.of(new Enlace("Ver sede y horarios", "/#sede")));
        if (contiene(t, "yape", "pago", "pagar", "plin", "tarjeta", "efectivo", "transferencia")) {
            Map<String, Object> y = pagoFeign.info();
            List<String> medios = new ArrayList<>();
            String yape = String.valueOf(y.getOrDefault("yapeNumero", "")), plin = String.valueOf(y.getOrDefault("plinNumero", ""));
            if (!yape.isBlank()) medios.add("Yape al " + yape);
            if (!plin.isBlank()) medios.add("Plin al " + plin);
            if (y.get("transferencia") instanceof Map<?, ?> tr && tr.get("cuenta") != null) medios.add("transferencia a la cuenta " + tr.get("banco") + " " + tr.get("cuenta"));
            String texto = medios.isEmpty() ? "Por ahora el pago es en la sede (efectivo)."
                    : "Puedes pagar con " + String.join(", ", medios) + ". Al reservar eliges el método, pagas el monto exacto y registras "
                    + "el número de operación desde tu cuenta. El personal lo confirma y te avisamos por correo. También puedes pagar en la sede.";
            return new Respuesta(texto, List.of("¿Cómo reservo una cita?"), List.of(new Enlace("Ir a mi cuenta", "/paciente")));
        }
        if (contiene(t, "domicilio", "casa", "a mi casa", "movilidad"))
            return new Respuesta("Sí, vamos a tu domicilio. Al reservar elige «A domicilio» y escribe tu dirección. Tiene un recargo de S/ "
                    + RECARGO_DOMICILIO.stripTrailingZeros().toPlainString() + ".", List.of("¿Cuál es el horario?"),
                    List.of(new Enlace("Reservar a domicilio", "/cita?modo=DOMICILIO")));
        if (contiene(t, "resultado", "informe", "pdf", "descargar", "ver mis"))
            return new Respuesta("Cuando tu resultado esté validado te enviamos un correo. Ingresas con tu correo y contraseña, lo ves en pantalla y lo descargas en PDF. "
                    + "Solo tú (y el médico que el laboratorio asigne) pueden verlo.", List.of("¿Cuánto demora el hemograma?"),
                    List.of(new Enlace("Ingresar", "/ingresar")));
        if (contiene(t, "reserv", "cita", "agendar", "separar", "turno"))
            return new Respuesta("Crea tu cuenta con tu correo, elige tus análisis, el lugar (sede o domicilio), la fecha y la hora. Te llega un correo con tu código de cita.",
                    List.of("¿Cómo pago con Yape?"), List.of(new Enlace("Reservar cita", "/cita"), new Enlace("Crear cuenta", "/registro")));
        if (contiene(t, "cuenta", "registr", "contrasena", "clave", "olvide", "correo"))
            return new Respuesta("Te registras con tu correo y una contraseña que solo tú conoces. Si la olvidaste, usa «¿Olvidaste tu contraseña?» y te enviamos un enlace a tu correo; nadie del laboratorio puede verla.",
                    List.of("¿Cómo reservo una cita?"), List.of(new Enlace("Crear cuenta", "/registro"), new Enlace("Recuperar contraseña", "/recuperar")));
        if (contiene(t, "orden medica", "orden del medico", "receta"))
            return new Respuesta("La mayoría de análisis no necesita orden médica. Los que sí (" + analisis.findByActivoTrueOrderByIdAsc().stream()
                    .filter(Analisis::isRequiereOrden).map(Analisis::getNombre).collect(Collectors.joining(", ")) + ") te lo indican al reservar: trae la orden el día de la cita.",
                    List.of("¿Cómo reservo una cita?"), List.of(new Enlace("Ver análisis", "/analisis")));
        if (contiene(t, "analisis", "examen", "examenes", "catalogo", "lista", "ofrecen"))
            return new Respuesta("Tenemos " + analisis.findByActivoTrueOrderByIdAsc().size() + " análisis de hematología, bioquímica, hormonas, uroanálisis, microbiología e inmunología. Pregúntame por uno, por ejemplo «¿cuánto cuesta el perfil lipídico?».",
                    SUGERENCIAS, List.of(new Enlace("Ver análisis y precios", "/analisis")));
        if (contiene(t, "hola", "buenas", "buenos", "hey", "saludos"))
            return new Respuesta("¡Hola! Soy el asistente del laboratorio. Te ayudo con horarios, precios, preparación y trámites. ¿Qué necesitas?", SUGERENCIAS, List.of());
        if (contiene(t, "gracias", "chao", "adios"))
            return new Respuesta("¡Con gusto! Que tengas un buen día.", List.of(), List.of());
        if (precio || prep || entrega)
            return new Respuesta("¿De qué análisis? Por ejemplo: hemograma, glucosa, perfil lipídico, tiroides u orina.", SUGERENCIAS,
                    List.of(new Enlace("Ver todos los precios", "/analisis")));

        return new Respuesta("No entendí bien tu consulta. Puedo ayudarte con horarios, precios, preparación, pagos, citas y resultados. "
                + "También puedes llamarnos al (051) 32 1450.", SUGERENCIAS, List.of());
    }

    private List<Analisis> mencionados(String t) {
        List<Analisis> todos = analisis.findByActivoTrueOrderByIdAsc();
        LinkedHashSet<String> codigos = new LinkedHashSet<>();
        ALIAS.entrySet().stream().sorted(Map.Entry.comparingByKey())
                .filter(e -> t.contains(e.getKey())).forEach(e -> codigos.add(e.getValue()));
        for (Analisis a : todos) {
            String n = AnalisisServiceImpl.normalizar(a.getNombre());
            if (t.contains(" " + a.getCodigo().toLowerCase() + " ") || t.contains(n)) codigos.add(a.getCodigo());
        }
        return codigos.stream().flatMap(c -> todos.stream().filter(a -> a.getCodigo().equals(c))).toList();
    }

    private static boolean contiene(String t, String... palabras) {
        for (String p : palabras) if (t.contains(p)) return true;
        return false;
    }

    private static Respuesta r(String s) {
        return new Respuesta(s, List.of(), List.of());
    }
}
