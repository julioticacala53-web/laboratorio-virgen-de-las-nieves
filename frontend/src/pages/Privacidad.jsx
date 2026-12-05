import { Footer } from '../components/PublicLayout.jsx'

export default function Privacidad() {
  return (
    <>
      <div className="pagehead"><div className="wrap"><h1 style={{ fontSize: 'clamp(30px,4vw,44px)' }}>Protección de datos personales</h1>
        <p>Cómo cuidamos tu información, según la Ley N° 29733 y su Reglamento (D.S. N° 016-2024-JUS).</p></div></div>
      <div className="wrap prose">
        <h2>¿Qué datos guardamos?</h2>
        <p>Tus datos de identificación (nombres, DNI, fecha de nacimiento, sexo), de contacto (correo y celular), tus citas, pagos y los resultados de tus análisis. Los datos de salud son <b>datos sensibles</b> y reciben la máxima protección.</p>
        <h2>¿Para qué los usamos?</h2>
        <p>Solo para atenderte: agendar tu cita, procesar tus muestras, emitir y entregarte tus resultados, y avisarte por correo. No los vendemos ni los compartimos con fines comerciales.</p>
        <h2>¿Quién puede ver tus resultados?</h2>
        <p>Tú, el personal autorizado del laboratorio y únicamente el médico al que el laboratorio asigne tu caso. Cada consulta queda registrada en un historial de auditoría que no se puede alterar.</p>
        <h2>¿Cómo los protegemos?</h2>
        <ul>
          <li>Conexión cifrada (HTTPS) en todo el portal.</li>
          <li>Contraseñas guardadas con cifrado irreversible (BCrypt). Nadie del laboratorio puede verlas.</li>
          <li>Bloqueo temporal ante intentos repetidos de ingreso y avisos por correo ante cambios en tu cuenta.</li>
          <li>Los correos que te enviamos no incluyen valores de tus análisis.</li>
          <li>Los informes en PDF llevan un código de verificación para comprobar su autenticidad.</li>
        </ul>
        <h2>¿Cuánto tiempo se conservan?</h2>
        <p>Los resultados forman parte de tu historia clínica y se conservan durante el plazo que establece la NTS N° 139-MINSA/2018/DGAIN, aunque dejes de usar el portal.</p>
        <h2>Tus derechos</h2>
        <p>Puedes acceder a tus datos y descargarlos desde <b>Mi cuenta → Descargar mis datos</b>, actualizar tu celular, y solicitar rectificación, cancelación u oposición acercándote a la sede con tu DNI o llamando al (051) 32 1450.</p>
      </div>
      <Footer />
    </>
  )
}
