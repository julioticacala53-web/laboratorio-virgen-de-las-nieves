import { useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Icon } from '../components/Icon.jsx'
import { Footer } from '../components/PublicLayout.jsx'
import Topo from '../components/Topo.jsx'
import { useAnalisis } from '../useAnalisis.js'
import { soles } from '../api.js'
import { Cinta, Contador, FraseLuz, Palabras, useProgreso, useRevelar } from '../components/Efectos.jsx'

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
    <div className="specimen" data-rv style={{ '--d': '.6s' }} aria-label="Ejemplo de informe de resultados">
      <div className="sp-h"><div><small>Informe · VN-2612-0041</small><b>Perfil lipídico</b></div><span className="st ok">Validado</span></div>
      <div className="sp-row"><span>Colesterol total</span><b>186 <small className="muted">mg/dL</small></b><Escala valor={186} max={200} lo={100} hi={260} /></div>
      <div className="sp-row"><span>Triglicéridos</span><b>162 <small className="muted">mg/dL</small></b><Escala valor={162} max={150} lo={40} hi={240} /></div>
      <div className="sp-row"><span>HDL</span><b>52 <small className="muted">mg/dL</small></b><Escala valor={52} min={40} lo={20} hi={90} /></div>
      <div className="sp-f"><span><Icon n="shield" style={{ width: 15, height: 15, verticalAlign: -3 }} /> Doble validación</span><span className="mono">K7MX·Q3TC·PA</span></div>
    </div>
  )
}

const RESPALDO = ['Hemograma completo', 'Glucosa', 'Perfil lipídico', 'Perfil tiroideo', 'Examen de orina', 'Creatinina', 'Hemoglobina glicosilada', 'Grupo sanguíneo']

const ETAPAS = [
  ['Reserva y paga', 'Elige tus análisis, la hora y si vienes a la sede o vamos a tu casa. Paga con Yape o en caja.'],
  ['Tomamos tu muestra', 'Un pinchazo rápido, en una sala tranquila. Tu tubo recibe un código único desde ese momento.'],
  ['Sigue cada etapa', 'Recibida, en análisis, en validación. Cada cambio queda registrado con fecha y responsable.', true],
  ['Dos firmas y listo', 'Otro profesional revisa y valida. Te llega un correo y descargas tu informe en PDF con QR.'],
]

export default function Inicio() {
  const nav = useNavigate()
  const [q, setQ] = useState('')
  const { lista, error } = useAnalisis()
  const raiz = useRef(null), tubo = useRef(null)
  useRevelar(raiz)
  useProgreso(tubo, { desde: 0.7, hasta: 0.6 })
  const nombres = lista?.length ? lista.map((a) => a.nombre) : RESPALDO
  return (
    <div className="inicio-c" ref={raiz}>
      <section className="hero-c"><div className="wrap">
        <div>
          <span className="sello" data-rv><Icon n="shield" />Laboratorio clínico · Patología clínica</span>
          <Palabras partes={[['Análisis clínicos con'], ['resultados confiables', 'em'], ['y en línea.']]} />
          <p className="lead" data-rv style={{ '--d': '.35s' }}>Reserva en un minuto, paga con Yape y sigue tu muestra paso a paso. Cada resultado es revisado por dos profesionales y lo descargas con un código QR que prueba que es auténtico.</p>
          <div className="hero-cta" data-rv style={{ '--d': '.45s' }}>
            <Link className="btn b-blue grande" to="/cita">Reservar cita <Icon n="arrow" /></Link>
            <Link className="btn b-line grande" to="/analisis">Ver análisis y precios</Link>
          </div>
          <div className="confianza" data-rv style={{ '--d': '.55s' }}>
            <div><span className="ck"><Icon n="check" /></span><span><b>Doble validación</b>dos profesionales firman</span></div>
            <div><span className="ck"><Icon n="check" /></span><span><b>Informe con QR</b>verificable en línea</span></div>
            <div><span className="ck"><Icon n="check" /></span><span><b>Toma a domicilio</b>o en nuestra sede</span></div>
          </div>
        </div>
        <div className="foto-hero" data-rv style={{ '--d': '.2s' }}>
          <img src="/img/hero.jpg" alt="Profesional del laboratorio revisando una muestra" />
          <span className="etq"><i />Resultados en línea 24/7</span>
          <Specimen />
        </div>
      </div></section>

      <Cinta items={nombres} />

      <section className="band" style={{ paddingBlock: 'clamp(48px,6vw,80px)' }}><div className="wrap">
        <div className="cifras">
          <div data-rv><b><Contador hasta={2} /></b><span>profesionales validan cada resultado</span></div>
          <div data-rv style={{ '--d': '.08s' }}><b><Contador hasta={lista?.length || 12} /></b><span>análisis con precio publicado</span></div>
          <div data-rv style={{ '--d': '.16s' }}><b><Contador hasta={100} despues="%" /></b><span>de informes con QR verificable</span></div>
          <div data-rv style={{ '--d': '.24s' }}><b>07:00</b><span>inicio de toma de muestras, lunes a sábado</span></div>
        </div>
      </div></section>

      <section className="band compromiso"><div className="wrap">
        <span className="eyebrow" data-rv>Nuestro compromiso</span>
        <FraseLuz texto="Cada muestra se procesa con equipos calibrados, la revisan dos profesionales y te llega al celular con un código que nadie puede falsificar." resaltar={[5, 6, 9, 10, 20, 21, 22]} />
      </div></section>

      <section className="band proceso" id="como"><div className="wrap tubo-wrap">
        <div className="tubo-h">
          <span className="eyebrow" data-rv>Cómo funciona</span>
          <Palabras as="h2" style={{ marginTop: 16 }} partes={[['Del pinchazo al informe,'], ['sin incertidumbre.', 'em']]} />
          <p className="muted" data-rv style={{ '--d': '.25s', marginTop: 14, maxWidth: '26em' }}>Siempre sabes en qué etapa está tu muestra. Cada cambio queda registrado con fecha y responsable.</p>
          <div className="foto-m" data-rv style={{ '--d': '.35s' }}><img src="/img/toma.jpg" alt="Toma de muestra a un paciente" loading="lazy" style={{ objectPosition: '50% 30%' }} /></div>
        </div>
        <div className="tubo" ref={tubo}>
          {ETAPAS.map(([t, d, chips], k) => (
            <div className="etapa" key={t} style={{ '--k': (k + 0.2) / ETAPAS.length }}>
              <span className="n">PASO 0{k + 1}</span><h3>{t}</h3><p>{d}</p>
              {chips && <div className="estados"><span className="st wait">Recibida</span><span className="st new">En análisis</span><span className="st new">En validación</span><span className="st ok">Lista</span></div>}
            </div>))}
        </div>
      </div></section>

      <section className="band"><div className="wrap">
        <div className="sec-h"><div><span className="eyebrow" data-rv>Catálogo</span><Palabras as="h2" style={{ marginTop: 16 }} partes={[['Precios y preparación,'], ['a la vista.', 'em']]} /></div>
          <form className="find" data-rv style={{ justifySelf: 'stretch' }} onSubmit={(e) => { e.preventDefault(); nav(`/analisis?q=${encodeURIComponent(q)}`) }}>
            <label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Busca un análisis: glucosa, tiroides…" aria-label="Buscar análisis" /></label>
            <button className="btn b-blue sm-btn">Buscar</button></form></div>
        {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
        <div className="lista">
          <div className="li th"><span>Análisis</span><span>Preparación</span><span>Entrega</span><span style={{ textAlign: 'right' }}>Precio</span><span /></div>
          {!lista && !error && <p className="loading">Cargando catálogo…</p>}
          {lista?.slice(0, 6).map((a, i) => (
            <Link className="li" key={a.id} to={`/cita?a=${a.id}`} data-rv style={{ '--d': `${i * 0.06}s` }}>
              <span><span className="n">{a.nombre}</span><span className="c">{a.categoria}</span></span>
              <span className="pr">{a.preparacion}</span><span className="t">{a.entrega}</span>
              <span className="p">{soles(a.precio)}</span><Icon n="arrow" className="go" />
            </Link>))}
        </div>
        {lista && <p style={{ marginTop: 22 }}><Link className="lnk" to="/analisis">Ver los {lista.length} análisis</Link></p>}
      </div></section>

      <section className="band" style={{ paddingTop: 0 }}><div className="wrap">
        <div className="sec-h"><div><span className="eyebrow" data-rv>Nuestro laboratorio</span><Palabras as="h2" style={{ marginTop: 16 }} partes={[['Tecnología y personal'], ['especializado.', 'em']]} /></div>
          <p data-rv>Trabajamos con equipos automatizados y control de calidad en cada corrida, bajo la norma técnica de salud vigente.</p></div>
        <div className="galeria">
          {[['lab.jpg', 'Área de procesamiento', 'Analizadores automatizados para hematología y bioquímica.'],
            ['microscopio.jpg', 'Control de calidad', 'Cada resultado se revisa antes de liberarse.'],
            ['tubos.jpg', 'Trazabilidad', 'Cada tubo lleva un código único desde la toma.']].map(([img, t, d], i) => (
            <figure key={t} data-rv style={{ '--d': `${i * 0.1}s` }}><div className="ph"><img src={`/img/${img}`} alt={t} loading="lazy" /></div><figcaption><b>{t}</b><span>{d}</span></figcaption></figure>))}
        </div>
      </div></section>

      <section className="band" style={{ paddingTop: 0 }}><div className="wrap">
        <div className="gar-n">
          {[['shield', 'Dos firmas', 'Quien procesa tu muestra no puede publicarla. Otro profesional revisa y valida.'],
            ['qr', 'Verificable', 'Cada PDF lleva un código QR para comprobar que lo emitimos nosotros.'],
            ['lock', 'Privado', 'Solo tú y el médico que asignemos ven tu resultado. Cada acceso queda registrado (Ley 29733).'],
            ['users', 'Tu médico, conectado', 'Le asignamos tu caso y lo recibe apenas se valida, sin papeles.']].map(([ic, t, d], i) => (
            <div className="gcard" key={t} data-rv style={{ '--d': `${i * 0.07}s` }}>
              <span className="gi"><Icon n={ic} /></span><h3>{t}</h3><p>{d}</p>
            </div>))}
        </div>
      </div></section>

      <section className="band" id="sede" style={{ paddingTop: 0 }}><div className="wrap sede">
        <div data-rv><figure className="duo" style={{ margin: 0 }}><img src="/img/sede.jpg" alt="Sala de espera de la sede" loading="lazy" /><figcaption>Sede principal</figcaption></figure></div>
        <div>
          <span className="eyebrow" data-rv>Visítanos</span>
          <Palabras as="h2" style={{ marginTop: 16 }} partes={[['Una sala tranquila,'], ['sin colas.', 'em']]} />
          <p className="muted" data-rv style={{ marginTop: 14, maxWidth: '30em' }}>Atención preferente para adultos mayores y gestantes. Si prefieres, vamos a tu casa.</p>
          <div className="hours" data-rv style={{ '--d': '.15s' }}><div><span>Lunes a viernes</span><b>07:00 – 19:00</b></div><div><span>Sábados</span><b>07:00 – 13:00</b></div><div><span>Toma de muestras</span><b>07:00 – 11:00</b></div></div>
          <div className="contact" data-rv style={{ '--d': '.25s' }}><div><Icon n="pin" />Av. Circunvalación 245, primer piso</div><div><Icon n="phone" /><span className="mono">(051) 32 1450 · 951 204 880</span></div></div>
        </div>
      </div></section>

      <section style={{ paddingBottom: 0 }}><div className="wrap">
        <div className="llamado" data-rv>
          <Topo semilla={5} lineas={12} cumbre={[560, 380]} />
          <div><Palabras as="h2" partes={[['¿Listo para tu'], ['próximo análisis?', 'em']]} />
            <p>Crea tu cuenta y reserva en un minuto. Tus resultados quedan guardados para compararlos en tu próximo control.</p></div>
          <div className="hero-cta">
            <Link className="btn b-blanco grande" to="/registro">Crear mi cuenta</Link><Link className="btn b-borde grande" to="/ingresar">Ya tengo cuenta</Link></div>
        </div>
      </div></section>
      <Footer />
    </div>
  )
}
