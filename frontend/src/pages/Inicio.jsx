import { useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Icon } from '../components/Icon.jsx'
import { Footer } from '../components/PublicLayout.jsx'
import Topo from '../components/Topo.jsx'
import { useAnalisis } from '../useAnalisis.js'
import { soles } from '../api.js'
import { Cinta, Contador, FraseLuz, Nieve, Palabras, useFoco, useProgreso, useRevelar } from '../components/Efectos.jsx'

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
    <div className="specimen" data-rv style={{ '--d': '.5s' }} aria-label="Ejemplo de informe de resultados">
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
  useFoco(raiz)
  useProgreso(tubo, { desde: 0.72, hasta: 0.62 })
  const nombres = lista?.length ? lista.map((a) => a.nombre) : RESPALDO
  return (
    <div className="inicio-n" ref={raiz}>
      <section className="hero-n">
        <div className="aurora" aria-hidden="true"><span /><span /><span /></div>
        <Topo semilla={2} />
        <Nieve />
        <div className="wrap">
          <div>
            <span className="eyebrow" data-rv>Laboratorio clínico · Patología clínica</span>
            <Palabras style={{ marginTop: 26 }} partes={[['Tus análisis,'], ['con la claridad', 'em'], ['de la nieve.']]} retraso={2} />
            <p className="lead" data-rv style={{ '--d': '.55s' }}>Reserva en un minuto, paga con Yape y sigue tu muestra paso a paso. Cuando dos profesionales validan tu resultado, te avisamos y lo descargas con un código que prueba que es auténtico.</p>
            <div className="hero-cta" data-rv style={{ '--d': '.7s' }}>
              <Link className="btn b-blue mag" to="/cita">Reservar cita <Icon n="arrow" /></Link>
              <Link className="btn b-line mag" to="/analisis">Ver análisis y precios</Link>
            </div>
            <div className="hero-meta" data-rv style={{ '--d': '.85s' }}>
              <div><b>7:00</b>toma de muestras, lun–sáb</div>
              <div><b><Contador hasta={2} despues="×" /></b>validación de cada resultado</div>
              <div><b>QR</b>informe verificable</div>
            </div>
          </div>
          <Specimen />
        </div>
        <a className="baja" href="#manifiesto" aria-label="Bajar"><span /></a>
      </section>

      <Cinta items={nombres} />

      <section className="manifiesto" id="manifiesto"><div className="wrap">
        <span className="eyebrow" data-rv>Nuestra promesa</span>
        <FraseLuz texto="Cada muestra cuenta una historia. La leemos con cuidado, dos profesionales la firman y te llega al celular con un código que nadie puede falsificar." resaltar={[9, 10, 22, 23, 24]} />
      </div></section>

      <section className="band" id="como"><div className="wrap tubo-wrap">
        <div className="tubo-h">
          <span className="eyebrow" data-rv>Cómo funciona</span>
          <Palabras as="h2" style={{ marginTop: 18 }} partes={[['Del pinchazo al informe,'], ['sin incertidumbre.', 'em']]} />
          <p className="muted" data-rv style={{ '--d': '.3s', marginTop: 18, maxWidth: '24em' }}>Baja despacio: así viaja tu muestra. Siempre sabes en qué etapa está, sin llamar para preguntar.</p>
        </div>
        <div className="tubo" ref={tubo}>
          {ETAPAS.map(([t, d, chips], k) => (
            <div className="etapa" key={t} style={{ '--k': (k + 0.2) / ETAPAS.length }}>
              <span className="n">0{k + 1}</span><h3>{t}</h3><p>{d}</p>
              {chips && <div className="estados"><span className="st wait">Recibida</span><span className="st new">En análisis</span><span className="st new">En validación</span><span className="st ok">Lista</span></div>}
            </div>))}
        </div>
      </div></section>

      <section className="cifras-b"><div className="wrap cifras">
        <div data-rv><b><Contador hasta={2} /></b><span>profesionales validan cada resultado</span></div>
        <div data-rv style={{ '--d': '.1s' }}><b><Contador hasta={lista?.length || 12} /></b><span>análisis con precio a la vista</span></div>
        <div data-rv style={{ '--d': '.2s' }}><b><Contador hasta={100} despues="%" /></b><span>de informes con QR verificable</span></div>
        <div data-rv style={{ '--d': '.3s' }}><b>24/7</b><span>tus resultados en línea</span></div>
      </div></section>

      <section className="band"><div className="wrap">
        <div className="sec-h"><div><span className="eyebrow" data-rv>Catálogo</span><Palabras as="h2" style={{ marginTop: 18 }} partes={[['Precios y preparación,'], ['a la vista.', 'em']]} /></div>
          <form className="find" data-rv style={{ justifySelf: 'stretch' }} onSubmit={(e) => { e.preventDefault(); nav(`/analisis?q=${encodeURIComponent(q)}`) }}>
            <label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Busca un análisis: glucosa, tiroides…" aria-label="Buscar análisis" /></label>
            <button className="btn b-blue sm-btn">Buscar</button></form></div>
        {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
        <div className="lista">
          <div className="li th"><span>Análisis</span><span>Preparación</span><span>Entrega</span><span style={{ textAlign: 'right' }}>Precio</span><span /></div>
          {!lista && !error && <p className="loading">Cargando catálogo…</p>}
          {lista?.slice(0, 6).map((a, i) => (
            <Link className="li foco" key={a.id} to={`/cita?a=${a.id}`} data-rv style={{ '--d': `${i * 0.07}s` }}>
              <span><span className="n">{a.nombre}</span><span className="c">{a.categoria}</span></span>
              <span className="pr">{a.preparacion}</span><span className="t">{a.entrega}</span>
              <span className="p">{soles(a.precio)}</span><Icon n="arrow" className="go" />
            </Link>))}
        </div>
        {lista && <p style={{ marginTop: 22 }}><Link className="lnk" to="/analisis">Ver los {lista.length} análisis</Link></p>}
      </div></section>

      <section className="band" style={{ paddingTop: 0 }}><div className="wrap">
        <div className="gar-n">
          {[['shield', 'Dos firmas', 'Quien procesa tu muestra no puede publicarla. Otro profesional revisa y valida.'],
            ['qr', 'Verificable', 'Cada PDF lleva un código QR para comprobar que lo emitimos nosotros.'],
            ['lock', 'Privado', 'Solo tú y el médico que asignemos ven tu resultado. Cada acceso queda registrado (Ley 29733).'],
            ['users', 'Tu médico, conectado', 'Le asignamos tu caso y lo recibe apenas se valida, sin papeles.']].map(([ic, t, d], i) => (
            <div className="gcard foco" key={t} data-rv style={{ '--d': `${i * 0.08}s` }}>
              <span className="gi"><Icon n={ic} /></span><h3>{t}</h3><p>{d}</p>
            </div>))}
        </div>
      </div></section>

      <section className="band" id="sede" style={{ paddingTop: 0 }}><div className="wrap sede">
        <div className="duo-w" data-rv><figure className="duo" style={{ margin: 0 }}><img src="/img/sede.jpg" alt="Sala de espera de la sede" loading="lazy" /><figcaption>Sede principal</figcaption></figure></div>
        <div>
          <span className="eyebrow" data-rv>Visítanos</span>
          <Palabras as="h2" style={{ marginTop: 18 }} partes={[['Una sala tranquila,'], ['sin colas.', 'em']]} />
          <p className="muted" data-rv style={{ marginTop: 14, maxWidth: '30em' }}>Atención preferente para adultos mayores y gestantes. Si prefieres, vamos a tu casa.</p>
          <div className="hours" data-rv style={{ '--d': '.15s' }}><div><span>Lunes a viernes</span><b>07:00 – 19:00</b></div><div><span>Sábados</span><b>07:00 – 13:00</b></div><div><span>Toma de muestras</span><b>07:00 – 11:00</b></div></div>
          <div className="contact" data-rv style={{ '--d': '.25s' }}><div><Icon n="pin" />Av. Circunvalación 245, primer piso</div><div><Icon n="phone" /><span className="mono">(051) 32 1450 · 951 204 880</span></div></div>
        </div>
      </div></section>

      <section className="cierre"><div className="halo" aria-hidden="true" /><Topo semilla={5} lineas={12} cumbre={[560, 380]} />
        <div className="wrap">
          <Palabras as="h2" partes={[['¿Listo para tu'], ['próximo análisis?', 'em']]} />
          <div className="hero-cta" data-rv style={{ justifyContent: 'center', marginTop: 34, '--d': '.4s' }}>
            <Link className="btn b-blue mag" to="/registro">Crear mi cuenta</Link><Link className="btn b-line mag" to="/ingresar">Ya tengo cuenta</Link></div>
        </div></section>
      <Cinta items={['Resultados con dos firmas', 'Informe con QR', 'Paga con Yape', 'Toma a domicilio', 'Sin colas']} invertir />
      <Footer />
    </div>
  )
}
