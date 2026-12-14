import { useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Icon } from '../components/Icon.jsx'
import { Footer } from '../components/PublicLayout.jsx'
import { useAnalisis } from '../useAnalisis.js'
import { soles } from '../api.js'
import { Contador, useRevelar } from '../components/Efectos.jsx'

/** Fila de la escala de referencia: zona normal, marcas y el valor (se usa en el informe). */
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

/* Mezcla miel → terracota letra por letra (como un degradado, pero compatible con la animación). */
const tono = (k, n) => {
  const a = [0xe0, 0xb1, 0x55], b = [0xc9, 0x66, 0x3d], t = n > 1 ? k / (n - 1) : 0
  return `rgb(${a.map((x, i) => Math.round(x + (b[i] - x) * t)).join(',')})`
}

/** Título que entra letra por letra; la parte en cursiva lleva el subrayado dibujado a mano. */
function TituloLetras({ lineas }) {
  let d = 0.1
  const letras = (txt, color) => [...txt].map((ch, k) => {
    const el = <span key={k} className="let" style={{ animationDelay: `${d.toFixed(2)}s`, color: color?.(k, txt.length) }}>{ch === ' ' ? ' ' : ch}</span>
    d += 0.03
    return el
  })
  return (
    <h1 className="m-h1" aria-label={lineas.map((l) => l[0]).join(' ')}>
      {lineas.map(([txt, em], i) => (
        <span className="ln" key={i} aria-hidden="true">
          {em
            ? <em>{letras(txt, tono)}<svg className="subr" viewBox="0 0 300 12" preserveAspectRatio="none"><path d="M2 8 Q 50 2, 100 6 T 198 5 T 298 7" stroke="currentColor" strokeWidth="2" fill="none" strokeLinecap="round" /></svg></em>
            : letras(txt)}
        </span>))}
    </h1>
  )
}

/* QR decorativo de 5×5 (las casillas "b" quedan en blanco). */
const QR = [1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 1]

const PASOS = [
  ['Reserva y paga', 'Elige tus análisis, la hora y si vienes a la sede o vamos a tu casa. Paga con Yape, Plin, transferencia o en caja. La reserva queda confirmada al instante.'],
  ['Tomamos tu muestra', 'Un pinchazo rápido, en una sala tranquila. Tu tubo recibe un código único desde ese momento.'],
  ['Sigue cada etapa', 'Recibida, en análisis, en validación. Cada cambio queda registrado con fecha y responsable.'],
  ['Dos firmas y listo', 'Otro profesional revisa y valida. Te llega un correo y descargas tu informe en PDF con QR verificable.'],
]

export default function Inicio() {
  const nav = useNavigate()
  const [q, setQ] = useState('')
  const { lista, error } = useAnalisis()
  const raiz = useRef(null)
  useRevelar(raiz)
  return (
    <div className="mi" ref={raiz}>
      <section className="m-hero">
        <div className="m-ekg" aria-hidden="true">
          <svg viewBox="0 0 1200 800" preserveAspectRatio="none"><path d="M0 400 L180 400 L200 380 L220 420 L240 400 L500 400 L520 340 L540 460 L560 380 L580 400 L820 400 L840 380 L860 420 L880 400 L1200 400" /></svg>
        </div>
        <div className="m-blob" aria-hidden="true" />
        <div className="m-grid">
          <div>
            <div className="m-meta mono-l" data-rv><span className="ln" />Laboratorio clínico · Patología clínica</div>
            <TituloLetras lineas={[['Resultados que'], ['puedes verificar.', true]]} />
            <p className="m-sub" data-rv style={{ '--d': '.12s' }}>Análisis clínicos con <strong>doble validación profesional</strong> y un código QR en cada informe. Sigues cada etapa de tu muestra, sin llamadas ni dudas.</p>
            <div className="m-actions" data-rv style={{ '--d': '.24s' }}>
              <Link className="btn b-blue" to="/cita">Reservar análisis <Icon n="arrow" /></Link>
              <a className="btn b-line" href="#proceso">Ver el proceso</a>
            </div>
          </div>
          <div className="m-fig-w" data-rv style={{ '--d': '.12s' }}>
            <div className="m-fig" aria-label="Ejemplo de informe de resultados">
              <span className="m-fig-tag mono-l"><span className="punto" /> Informe · VN-2612-0041</span>
              <div className="m-vals">
                <div className="m-row"><span>Colesterol total</span><span className="v">186<small>mg/dL</small></span></div>
                <div className="m-row"><span>Triglicéridos</span><span className="v alto">162<small>mg/dL</small></span></div>
                <div className="m-row"><span>HDL</span><span className="v">52<small>mg/dL</small></span></div>
                <div className="m-row"><span>Doble validación</span><span className="v mono" style={{ fontSize: 15 }}>K7·Q3·PA</span></div>
              </div>
              <div className="m-fig-f">
                <div className="m-qr" aria-hidden="true">{QR.map((v, i) => <i key={i} className={v ? '' : 'b'} />)}</div>
                <div className="m-qr-l"><strong>Verificable</strong>Escanea el QR del PDF para comprobar su autenticidad.</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <div className="m-trust" id="sede">
        <div><span className="mono-l">Horario</span><strong>Lun–Vie 07–19 · Sáb 07–13</strong><span className="d">Toma de muestras 07–11</span></div>
        <div><span className="mono-l">Dirección</span><strong>Av. Circunvalación 245</strong><span className="d">Primer piso · atención preferente</span></div>
        <div><span className="mono-l">Contacto</span><strong><a href="tel:+5151321450" style={{ textDecoration: 'none' }}>(051) 32 1450</a> · 951 204 880</strong><span className="d">Paga con Yape, Plin, transferencia o en caja</span></div>
      </div>

      <div className="m-tl">
        <div className="m-tl-in">
          <div className="m-tl-h">
            <span className="mono-l raya" data-rv>Seguimiento de tu muestra</span>
            <h2 data-rv>Cada paso de tu muestra, <em>visible</em> desde el inicio.</h2>
          </div>
          <div className="m-timeline" data-rv>
            {[['07:42', 'Recibida', 'Código único asignado al tubo', 'ok'], ['08:15', 'En análisis', 'Equipos automatizados calibrados', 'ok'],
              ['09:30', 'En validación', 'Segunda firma profesional', 'ahora'], ['—', 'Lista', 'PDF con QR verificable', '']].map(([h, t, d, e], k) => (
              <div className={`t-step ${e}`} key={t}>
                <span className="hora">{h}</span><div className="t-node">0{k + 1}</div><h3>{t}</h3><p>{d}</p>
              </div>))}
          </div>
        </div>
      </div>

      <section className="m-sec" id="proceso">
        <div className="m-head" data-rv>
          <span className="m-num raya">01 — Proceso</span>
          <div><h2 className="m-title">Sabes exactamente<br />en qué <em>etapa</em> está.</h2>
            <p className="m-lead">Cada cambio queda registrado con fecha y responsable. Sin incertidumbre, sin llamadas innecesarias.</p></div>
        </div>
        <div className="m-bento">
          {PASOS.map(([t, d], k) => (
            <div className={`m-card b${k + 1}`} key={t} data-rv style={{ '--d': `${k * 0.12}s` }}>
              <div><span className="mono-l">Paso 0{k + 1}</span><h3>{t}</h3><p>{d}</p>
                {k === 2 && <div className="estados"><span className="st wait">Recibida</span><span className="st new">En análisis</span><span className="st new">En validación</span><span className="st ok">Lista</span></div>}
              </div>
              {k === 0 && <div className="m-big">01</div>}
              {k === 3 && <Link to="/cita" className="flecha" aria-label="Reservar cita">→</Link>}
            </div>))}
        </div>
      </section>

      <section className="m-sec" style={{ paddingTop: 0 }}>
        <div className="m-head" data-rv>
          <span className="m-num raya">02 — Análisis</span>
          <div><h2 className="m-title">Precios y preparación, <em>a la vista.</em></h2>
            <form className="m-find" onSubmit={(e) => { e.preventDefault(); nav(`/analisis?q=${encodeURIComponent(q)}`) }}>
              <label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Busca un análisis: glucosa, tiroides…" aria-label="Buscar análisis" /></label>
              <button className="btn b-blue sm-btn">Buscar</button></form></div>
        </div>
        {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
        <div className="m-list">
          <div className="m-li th"><span>Análisis</span><span>Preparación</span><span>Entrega</span><span style={{ textAlign: 'right' }}>Precio</span><span /></div>
          {!lista && !error && <p className="loading">Cargando catálogo…</p>}
          {lista?.slice(0, 6).map((a, i) => (
            <Link className="m-li" key={a.id} to={`/cita?a=${a.id}`} data-rv style={{ '--d': `${i * 0.06}s` }}>
              <span><span className="n">{a.nombre}</span><span className="c">{a.categoria}</span></span>
              <span className="pr">{a.preparacion}</span><span className="t">{a.entrega}</span>
              <span className="p">{soles(a.precio)}</span><Icon n="arrow" className="go" />
            </Link>))}
        </div>
        {lista && <Link className="m-mas" to="/analisis">Ver los {lista.length} análisis <Icon n="arrow" /></Link>}
      </section>

      <section className="m-manif" id="compromiso">
        <div className="m-manif-in">
          <div className="m-manif-h" data-rv>
            <span className="mono-l raya">03 — Compromiso</span>
            <h2>Nada se publica sin una <em>segunda mirada.</em></h2>
          </div>
          <div className="m-prin">
            {[['Dos firmas', 'Quien procesa tu muestra no puede publicarla. Otro profesional revisa y valida. Sin excepciones.'],
              ['Verificable', 'Cada PDF lleva un código QR que permite comprobar en línea que lo emitimos nosotros.'],
              ['Privado', 'Solo tú y el médico que asignemos ven tu resultado. Cada acceso queda registrado (Ley 29733 de protección de datos personales).']].map(([t, d], k) => (
              <div className="m-pr" key={t} data-rv>
                <span className="ghost" aria-hidden="true">0{k + 1}</span>
                <span className="nl">0{k + 1} /</span>
                <div><h3>{t}</h3><p>{d}</p></div>
              </div>))}
          </div>
        </div>
      </section>

      <section className="m-sec">
        <h2 className="m-title" data-rv style={{ fontSize: 'clamp(1.9rem,3.6vw,3rem)', maxWidth: '20ch', marginBottom: 64 }}>Lo que puedes <em>esperar</em> siempre.</h2>
        <div className="m-stats-g">
          <div className="m-stat" data-rv><div className="num"><Contador hasta={2} /></div><span className="mono-l">Firmas por informe</span><p>Dos profesionales distintos revisan cada resultado antes de publicarlo.</p></div>
          <div className="m-stat" data-rv style={{ '--d': '.12s' }}><div className="num"><Contador hasta={24} /><span className="suf">/7</span></div><span className="mono-l">Acceso en línea</span><p>Consulta tus resultados desde cualquier dispositivo, a cualquier hora.</p></div>
          <div className="m-stat" data-rv style={{ '--d': '.24s' }}><div className="num"><Contador hasta={100} /><span className="suf">%</span></div><span className="mono-l">Informes con QR</span><p>Todos nuestros informes incluyen verificación de autenticidad.</p></div>
          <div className="m-stat" data-rv style={{ '--d': '.36s' }}><div className="num"><Contador hasta={lista?.length || 12} /></div><span className="mono-l">Análisis disponibles</span><p>Con precio y preparación publicados en el catálogo.</p></div>
        </div>
      </section>

      <div className="m-cta">
        <span className="mono-l" data-rv>Empieza hoy</span>
        <h2 data-rv style={{ '--d': '.12s' }}>Tu próximo control<br />empieza <em>aquí.</em></h2>
        <p data-rv style={{ '--d': '.24s' }}>Crea tu cuenta y reserva en un minuto. Tus resultados quedan guardados para compararlos en el tiempo.</p>
        <div className="m-actions" data-rv style={{ '--d': '.3s' }}>
          <Link className="btn b-blue" to="/registro">Crear cuenta</Link>
          <Link className="btn b-line" to="/ingresar">Ya tengo cuenta</Link>
        </div>
      </div>
      <Footer />
    </div>
  )
}
