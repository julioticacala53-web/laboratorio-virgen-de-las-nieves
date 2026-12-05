import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Icon } from '../components/Icon.jsx'
import { Footer } from '../components/PublicLayout.jsx'
import Topo from '../components/Topo.jsx'
import { useAnalisis } from '../useAnalisis.js'
import { soles } from '../api.js'

/** Fila de la escala de referencia: zona normal, marcas y el valor. */
export function Escala({ valor, min, max, lo, hi }) {
  const p = (v) => `${Math.max(2, Math.min(98, ((v - lo) / (hi - lo)) * 100))}%`
  const fuera = (min != null && valor < min) || (max != null && valor > max)
  return (
    <div className="scale" aria-hidden="true">
      <span className="ok-zone" style={{ left: p(min ?? lo), right: `calc(100% - ${p(max ?? hi)})` }} />
      {[0.25, 0.5, 0.75].map((t) => <span key={t} className="tick" style={{ left: `${t * 100}%` }} />)}
      <span className={`dot ${fuera ? 'out' : ''}`} style={{ left: p(valor) }} />
    </div>
  )
}

function Specimen() {
  return (
    <div className="specimen rv rv3" aria-label="Ejemplo de informe de resultados">
      <div className="sp-h"><div><small>Informe · VN-2612-0041</small><b>Perfil lipídico</b></div><span className="st ok">Validado</span></div>
      <div className="sp-row"><span>Colesterol total</span><b>186 <small className="muted">mg/dL</small></b><Escala valor={186} max={200} lo={100} hi={260} /></div>
      <div className="sp-row"><span>Triglicéridos</span><b>162 <small className="muted">mg/dL</small></b><Escala valor={162} max={150} lo={40} hi={240} /></div>
      <div className="sp-row"><span>HDL</span><b>52 <small className="muted">mg/dL</small></b><Escala valor={52} min={40} lo={20} hi={90} /></div>
      <div className="sp-f"><span><Icon n="shield" style={{ width: 15, height: 15, verticalAlign: -3 }} /> Doble validación</span><span className="mono">K7MX·Q3TC·PA</span></div>
    </div>
  )
}

export default function Inicio() {
  const nav = useNavigate()
  const [q, setQ] = useState('')
  const { lista, error } = useAnalisis()
  return (
    <>
      <section className="hero">
        <Topo semilla={2} />
        <div className="wrap">
          <div>
            <span className="eyebrow rv">Laboratorio clínico · Patología clínica</span>
            <h1 className="rv" style={{ marginTop: 26 }}>Tus análisis, <em>con la claridad</em> de la nieve.</h1>
            <p className="lead rv rv2">Reserva en un minuto, paga con Yape y sigue tu muestra paso a paso. Cuando dos profesionales validan tu resultado, te avisamos y lo descargas con un código que prueba que es auténtico.</p>
            <div className="hero-cta rv rv2">
              <Link className="btn b-blue" to="/cita">Reservar cita <Icon n="arrow" /></Link>
              <Link className="btn b-line" to="/analisis">Ver análisis y precios</Link>
            </div>
            <div className="hero-meta rv rv3">
              <div><b>7:00</b>toma de muestras, lun–sáb</div>
              <div><b>2×</b>validación de cada resultado</div>
              <div><b>QR</b>informe verificable</div>
            </div>
          </div>
          <Specimen />
        </div>
      </section>

      <section className="band" id="como" style={{ paddingTop: 40 }}><div className="wrap">
        <div className="sec-h"><div><span className="eyebrow">Cómo funciona</span><h2 style={{ marginTop: 18 }}>Del pinchazo al informe, <em className="s">sin incertidumbre.</em></h2></div>
          <p>Siempre sabes en qué etapa está tu muestra. Nada de llamar para preguntar.</p></div>
        <div className="pasos3">
          <div className="paso"><span className="n">01</span><h3>Reserva y paga</h3><p>Elige tus análisis, la hora y si vienes a la sede o vamos a tu casa. Paga con Yape o en caja.</p></div>
          <div className="paso"><span className="n">02</span><h3>Sigue tu muestra</h3><p>Cada cambio queda registrado con fecha y responsable.</p>
            <div className="estados"><span className="st wait">Recibida</span><span className="st new">En análisis</span><span className="st new">En validación</span><span className="st ok">Lista</span></div></div>
          <div className="paso"><span className="n">03</span><h3>Recibe tu informe</h3><p>Te llega un correo. Ves cada valor con su rango, lo comparas con el anterior y lo descargas en PDF.</p></div>
        </div>
      </div></section>

      <section className="band" style={{ paddingTop: 0 }}><div className="wrap">
        <div className="sec-h"><div><span className="eyebrow">Catálogo</span><h2 style={{ marginTop: 18 }}>Precios y preparación, <em className="s">a la vista.</em></h2></div>
          <form className="find" style={{ justifySelf: 'stretch' }} onSubmit={(e) => { e.preventDefault(); nav(`/analisis?q=${encodeURIComponent(q)}`) }}>
            <label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Busca un análisis: glucosa, tiroides…" aria-label="Buscar análisis" /></label>
            <button className="btn b-blue sm-btn">Buscar</button></form></div>
        {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
        <div className="lista">
          <div className="li th"><span>Análisis</span><span>Preparación</span><span>Entrega</span><span style={{ textAlign: 'right' }}>Precio</span><span /></div>
          {!lista && !error && <p className="loading">Cargando catálogo…</p>}
          {lista?.slice(0, 6).map((a) => (
            <Link className="li" key={a.id} to={`/cita?a=${a.id}`}>
              <span><span className="n">{a.nombre}</span><span className="c">{a.categoria}</span></span>
              <span className="pr">{a.preparacion}</span><span className="t">{a.entrega}</span>
              <span className="p">{soles(a.precio)}</span><Icon n="arrow" className="go" />
            </Link>))}
        </div>
        {lista && <p style={{ marginTop: 22 }}><Link className="lnk" to="/analisis">Ver los {lista.length} análisis</Link></p>}
      </div></section>

      <section className="band" style={{ paddingTop: 0 }}><div className="wrap">
        <div className="garantias">
          <div className="gar"><Icon n="shield" /><h3>Dos firmas</h3><p>Quien procesa tu muestra no puede publicarla. Otro profesional revisa y valida.</p></div>
          <div className="gar"><Icon n="qr" /><h3>Verificable</h3><p>Cada PDF lleva un código QR para comprobar que lo emitimos nosotros.</p></div>
          <div className="gar"><Icon n="lock" /><h3>Privado</h3><p>Solo tú y el médico que asignemos ven tu resultado. Cada acceso queda registrado (Ley 29733).</p></div>
          <div className="gar"><Icon n="users" /><h3>Tu médico, conectado</h3><p>Le asignamos tu caso y lo recibe apenas se valida, sin papeles.</p></div>
        </div>
      </div></section>

      <section className="band" id="sede" style={{ paddingTop: 0 }}><div className="wrap sede">
        <figure className="duo" style={{ margin: 0 }}><img src="/img/sede.jpg" alt="Sala de espera de la sede" loading="lazy" /><figcaption>Sede principal</figcaption></figure>
        <div>
          <span className="eyebrow">Visítanos</span>
          <h2 style={{ marginTop: 18 }}>Una sala tranquila, <em className="s">sin colas.</em></h2>
          <p className="muted" style={{ marginTop: 14, maxWidth: '30em' }}>Atención preferente para adultos mayores y gestantes. Si prefieres, vamos a tu casa.</p>
          <div className="hours"><div><span>Lunes a viernes</span><b>07:00 – 19:00</b></div><div><span>Sábados</span><b>07:00 – 13:00</b></div><div><span>Toma de muestras</span><b>07:00 – 11:00</b></div></div>
          <div className="contact"><div><Icon n="pin" />Av. Circunvalación 245, primer piso</div><div><Icon n="phone" /><span className="mono">(051) 32 1450 · 951 204 880</span></div></div>
        </div>
      </div></section>

      <section className="cierre"><Topo semilla={5} lineas={12} cumbre={[560, 380]} />
        <div className="wrap">
          <h2>¿Listo para tu <em className="s">próximo análisis?</em></h2>
          <div className="hero-cta" style={{ justifyContent: 'center', marginTop: 30 }}>
            <Link className="btn b-blue" to="/registro">Crear mi cuenta</Link><Link className="btn b-line" to="/ingresar">Ya tengo cuenta</Link></div>
        </div></section>
      <Footer />
    </>
  )
}
