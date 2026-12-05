import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Icon } from '../components/Icon.jsx'
import { Footer } from '../components/PublicLayout.jsx'
import { useAnalisis } from '../useAnalisis.js'

export function AnalisisCard({ a }) {
  return (
    <article className="card an">
      <span className="tag" style={{ alignSelf: 'flex-start' }}>{a.categoria}</span>
      <h3>{a.nombre}</h3>
      <div className="meta"><div><Icon n="drop" />{a.preparacion}</div><div><Icon n="clock" />Entrega: {a.entrega}</div></div>
      <div className="foot"><span className="price"><small>S/</small>{Number(a.precio)}</span>
        <Link className="btn b-ghost" to={`/cita?a=${a.id}`}>Reservar <Icon n="arrow" /></Link></div>
    </article>
  )
}

export default function Inicio() {
  const nav = useNavigate()
  const [q, setQ] = useState('')
  const { lista, error } = useAnalisis()
  const buscar = (t) => nav(`/analisis?q=${encodeURIComponent(t)}`)
  return (
    <>
      <div className="hero">
        <svg className="ridge" viewBox="0 0 1440 150" preserveAspectRatio="none" aria-hidden="true"><path fill="currentColor" d="M0 150V96l120-38 90 26 150-70 110 52 80-22 170 64 130-48 110 30 160-72 120 56 100-20 100 46V150z" /></svg>
        <div className="wrap">
          <div>
            <span className="tag"><Icon n="shield" style={{ width: 16, height: 16 }} />Resultados validados por profesionales</span>
            <h1 style={{ marginTop: 18 }}>Tus análisis clínicos, claros y a tiempo.</h1>
            <p className="lead">Reserva tu cita en minutos, acércate a la sede o pide la toma a domicilio, y revisa tus resultados desde aquí apenas estén listos.</p>
            <form className="find" onSubmit={(e) => { e.preventDefault(); buscar(q) }}>
              <label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="¿Qué análisis necesitas?" aria-label="Buscar análisis" /></label>
              <button className="btn b-blue">Buscar</button>
            </form>
            <div className="quick"><span>Más buscados:</span>
              {['Hemograma', 'Glucosa', 'Lipídico', 'Orina'].map((t) => <button key={t} className="chip" onClick={() => buscar(t)}>{t}</button>)}
            </div>
          </div>
          <div className="photo">
            <img src="/img/hero.jpg" alt="Profesional del laboratorio revisando una muestra" />
            <div className="float b"><div className="ico b"><Icon n="clock" /></div><div><b>Toma de muestras</b><small>Lun a sáb · 7:00 a 11:00</small></div></div>
            <div className="float a"><div className="ico g"><Icon n="check" /></div><div><b>Resultados en línea</b><small>Te avisamos apenas estén listos</small></div></div>
          </div>
        </div>
      </div>
      <div className="wrap"><div className="trio">
        <Link className="card qa" to="/ingresar"><div className="ico b"><Icon n="file" /></div><div><h3>Ver mis resultados</h3><p>Ingresa con tu correo y descárgalo en PDF.</p></div><Icon n="arrow" className="go" /></Link>
        <Link className="card qa" to="/cita"><div className="ico r"><Icon n="cal" /></div><div><h3>Reservar una cita</h3><p>Elige el día y la hora que te acomode.</p></div><Icon n="arrow" className="go" /></Link>
        <Link className="card qa" to="/cita?modo=DOMICILIO"><div className="ico g"><Icon n="van" /></div><div><h3>Toma a domicilio</h3><p>Vamos a tu casa con todo el material.</p></div><Icon n="arrow" className="go" /></Link>
      </div></div>
      <section className="band"><div className="wrap">
        <div className="head"><div><h2>Análisis más solicitados</h2><p>Precio, preparación y tiempo de entrega a la vista, antes de reservar.</p></div><Link className="btn b-line" to="/analisis">Ver todos los análisis<Icon n="arrow" /></Link></div>
        {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
        {!lista && !error && <p className="loading">Cargando catálogo…</p>}
        {lista && <div className="grid3">{lista.slice(0, 6).map((a) => <AnalisisCard key={a.id} a={a} />)}</div>}
      </div></section>
      <section className="band dark" id="como"><div className="wrap">
        <h2 style={{ color: '#fff' }}>Así de simple</h2><p style={{ marginTop: 10, maxWidth: '40em' }}>Del registro al informe firmado, sin colas innecesarias.</p>
        <div className="steps">
          <div className="step"><img src="/img/toma.jpg" alt="Atención a una paciente" style={{ objectPosition: 'center 30%' }} /><h3><i>1</i>Reservas en línea</h3><p>Eliges tus análisis, la fecha y si vienes a la sede o vamos a tu casa.</p></div>
          <div className="step"><img src="/img/pipeta.jpg" alt="Procesamiento de muestras" /><h3><i>2</i>Procesamos tu muestra</h3><p>Sigue tu muestra en tiempo real: recibida, en análisis, en validación y publicada.</p></div>
          <div className="step"><img src="/img/atencion.jpg" alt="Médica explicando resultados" /><h3><i>3</i>Recibes tu informe</h3><p>Te avisamos por correo; lo descargas en PDF con código de verificación.</p></div>
        </div>
      </div></section>
      <section className="band"><div className="wrap">
        <div className="head"><div><h2>Pensado para tu tranquilidad</h2><p>Seguridad de nivel clínico y comodidad desde tu celular.</p></div></div>
        <div className="feats">
          <div className="feat"><div className="ico r"><Icon n="wallet" /></div><h3>Paga con Yape</h3><p>Yapea el monto exacto, registra la operación y listo. También puedes pagar en la sede.</p></div>
          <div className="feat"><div className="ico b"><Icon n="lock" /></div><h3>Tus datos, protegidos</h3><p>Conexión cifrada, contraseña que nadie del laboratorio puede ver y registro de cada acceso (Ley 29733).</p></div>
          <div className="feat"><div className="ico g"><Icon n="qr" /></div><h3>Informe verificable</h3><p>Cada PDF lleva un código QR para comprobar que es auténtico.</p><Link to="/verificar" className="lnk">Verificar un informe →</Link></div>
          <div className="feat"><div className="ico b"><Icon n="users" /></div><h3>Tu médico en línea</h3><p>El laboratorio asigna tu caso a tu médico para que vea el resultado apenas se valide.</p></div>
        </div>
      </div></section>
      <section className="band" id="sede"><div className="wrap sede">
        <img src="/img/sede.jpg" alt="Sala de espera de la sede" />
        <div>
          <h2>Sede principal</h2><p className="muted" style={{ marginTop: 10 }}>Sala de espera cómoda, atención preferente para adultos mayores y gestantes.</p>
          <div className="hours"><div><span>Lunes a viernes</span><b>7:00 – 19:00</b></div><div><span>Sábados</span><b>7:00 – 13:00</b></div><div><span>Toma de muestras</span><b>7:00 – 11:00</b></div></div>
          <div className="contact"><div><Icon n="pin" />Av. Circunvalación 245, primer piso</div><div><Icon n="phone" />(051) 32 1450 · 951 204 880</div></div>
        </div>
      </div></section>
      <Footer />
    </>
  )
}
