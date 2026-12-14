import { useEffect, useMemo, useState } from 'react'
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import { Icon } from '../components/Icon.jsx'
import { useToast } from '../components/Toast.jsx'
import { useAnalisis, useInfo } from '../useAnalisis.js'
import { api, diaCorto, fechaLarga, isoLocal, soles } from '../api.js'
import PagoEnLinea from '../components/PagoEnLinea.jsx'
import { METODOS, Marca, disponible } from '../components/MetodoPago.jsx'

const SLOTS = ['7:00', '7:30', '8:00', '8:30', '9:00', '9:30', '10:00', '10:30', '11:00']
const RECARGO = 15

/** /cita (pública): invita a crear cuenta o ingresar; si ya es paciente lo lleva a reservar. */
export function CitaPublica() {
  const { perfil } = useAuth()
  const [params] = useSearchParams()
  const q = params.toString() ? '?' + params : ''
  if (perfil?.rol === 'PACIENTE') return <Navigate to={'/paciente/reservar' + q} replace />
  return (
    <div className="wrap" style={{ padding: '56px 0 80px' }}><div className="card done" style={{ maxWidth: 640, margin: '0 auto' }}>
      <div className="ico b"><Icon n="cal" /></div>
      <h1 className="h2">Reserva tu cita en línea</h1>
      {perfil
        ? <p className="muted" style={{ marginTop: 10 }}>Las citas se reservan con una cuenta de paciente. Tu cuenta es de {perfil.rol === 'MEDICO' ? 'médico' : 'personal del laboratorio'}.</p>
        : <>
          <p className="muted" style={{ marginTop: 10 }}>Para que tu cita, tu pago y tus resultados queden protegidos en tu cuenta, ingresa o crea una cuenta gratis con tu correo.</p>
          <div style={{ marginTop: 22, display: 'flex', gap: 10, justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link className="btn b-red" to="/registro">Crear cuenta</Link>
            <Link className="btn b-line" to={`/ingresar?next=${encodeURIComponent('/paciente/reservar' + q)}`}>Ya tengo cuenta</Link>
          </div>
          <p className="note">¿Solo quieres consultar? Mira los <Link to="/analisis" className="lnk">precios y la preparación</Link>.</p>
        </>}
    </div></div>
  )
}

export default function Cita() {
  const { perfil } = useAuth()
  const [params] = useSearchParams()
  const toast = useToast()
  const nav = useNavigate()
  const info = useInfo()
  const { lista } = useAnalisis()
  const [pick, setPick] = useState(() => (params.get('a') ? [Number(params.get('a'))] : []))
  const [modo, setModo] = useState(params.get('modo') === 'DOMICILIO' ? 'DOMICILIO' : 'SEDE')
  const [direccion, setDireccion] = useState('')
  const [medico, setMedico] = useState('')
  const [orden, setOrden] = useState(false)
  const [metodo, setMetodo] = useState('YAPE')
  const dias = useMemo(() => [...Array(16)].map((_, i) => { const d = new Date(); d.setDate(d.getDate() + i); return d }).filter((d) => d.getDay() !== 0).slice(0, 12), [])
  const [dia, setDia] = useState(1)
  const [slot, setSlot] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState('')
  const [hecha, setHecha] = useState(null)
  const [pagar, setPagar] = useState(false)
  const [ocupados, setOcupados] = useState(null)

  useEffect(() => { if (info && !disponible(info, metodo)) setMetodo(['YAPE', 'PLIN', 'TRANSFERENCIA'].find((m) => disponible(info, m)) || 'SEDE') }, [info, metodo])
  useEffect(() => {
    let vivo = true
    setOcupados(null)
    api(`/disponibilidad?fecha=${isoLocal(dias[dia])}&modalidad=${modo}`).then((o) => {
      if (!vivo) return
      setOcupados(o)
      setSlot((s) => (s && !o.includes(s) ? s : SLOTS.find((x) => !o.includes(x)) || ''))
    }).catch(() => vivo && setOcupados([]))
    return () => { vivo = false }
  }, [dia, modo, dias])

  const elegidos = (lista || []).filter((a) => pick.includes(a.id))
  const conOrden = elegidos.filter((a) => a.requiereOrden)
  const ayuno = Math.max(0, ...elegidos.map((a) => a.ayunoHoras))
  const total = elegidos.reduce((s, a) => s + Number(a.precio), 0) + (modo === 'DOMICILIO' ? RECARGO : 0)
  const d = dias[dia]
  const dc = diaCorto(d)
  const lleno = ocupados && SLOTS.every((s) => ocupados.includes(s))

  const confirmar = async () => {
    setError('')
    if (!pick.length) return setError('Elige al menos un análisis')
    if (modo === 'DOMICILIO' && direccion.trim().length < 8) return setError('Escribe tu dirección completa para la toma a domicilio')
    if (conOrden.length && !orden) return setError('Confirma que tienes la orden médica')
    if (!slot) return setError('Elige una hora disponible')
    setEnviando(true)
    const [h, m] = slot.split(':')
    try {
      const c = await api('/paciente/citas', { method: 'POST', body: { analisisIds: pick, modalidad: modo, fechaHora: `${isoLocal(d)}T${h.padStart(2, '0')}:${m}:00`, direccion: modo === 'DOMICILIO' ? direccion : null, medicoSolicitante: medico || null, tieneOrden: orden, metodoPago: metodo } })
      setHecha(c); window.scrollTo(0, 0); toast('Cita reservada. Te enviamos un correo.')
    } catch (e) { setError(e.message) } finally { setEnviando(false) }
  }

  if (hecha) {
    return (
      <div className="card done" style={{ margin: '12px auto 40px', maxWidth: 680 }}>
        <div className="ico g"><Icon n="check" /></div><h1 className="h2">Tu cita está reservada</h1>
        <p className="muted" style={{ marginTop: 8, textTransform: 'capitalize' }}>{fechaLarga(hecha.fechaHora)}, {slot} a. m. · {modo === 'DOMICILIO' ? 'A domicilio' : 'Sede principal'}</p>
        <div className="code">{hecha.codigo}</div>
        <p className="muted sm">Presenta este código y tu DNI. {ayuno ? `Ven con ${ayuno} horas de ayuno.` : 'No requiere ayuno.'}</p>
        {hecha.pago.metodo !== 'SEDE' && hecha.pago.estado !== 'POR_CONFIRMAR' && <div className="yape-cta"><div><b>Paga ahora con {METODOS[hecha.pago.metodo].nombre.toLowerCase().startsWith('transf') ? 'transferencia' : METODOS[hecha.pago.metodo].nombre}</b><small>{soles(hecha.total)} · así ahorras tiempo en la sede</small></div><button className="btn b-red" onClick={() => setPagar(true)}><Icon n="wallet" />Pagar ahora</button></div>}
        {hecha.pago.estado === 'POR_CONFIRMAR' && <div className="ok-msg" style={{ marginTop: 16 }}>Registramos tu pago. El personal lo confirmará y te avisaremos por correo.</div>}
        <div style={{ display: 'flex', gap: 10, justifyContent: 'center', marginTop: 22, flexWrap: 'wrap' }}><Link className="btn b-blue" to="/paciente">Ver mis citas</Link><button className="btn b-line" onClick={() => nav(0)}>Reservar otra</button></div>
        {pagar && <PagoEnLinea cita={hecha} onClose={() => setPagar(false)} onPagado={(c) => { setHecha(c); setPagar(false); toast('Pago registrado. Te avisaremos al confirmarlo.') }} />}
      </div>
    )
  }

  return (
    <>
      <div className="mh"><div><h1 className="h2">Reservar cita</h1><p>Hola, {perfil.nombres.split(' ')[0]}. Elige tus análisis, el lugar, la hora y cómo pagar.</p></div></div>
      <div className="book" style={{ padding: 0 }}>
        <div>
          <div className="card blk"><h3><i>1</i>Análisis</h3>
            <div className="picked">{elegidos.length ? elegidos.map((a) => <button key={a.id} type="button" className="chip" onClick={() => setPick(pick.filter((x) => x !== a.id))} aria-label={`Quitar ${a.nombre}`}>{a.nombre} ✕</button>) : <span className="muted sm">Aún no eliges análisis.</span>}</div>
            <select className="in" value="" onChange={(e) => e.target.value && setPick([...pick, Number(e.target.value)])} aria-label="Agregar análisis">
              <option value="">+ Agregar análisis</option>
              {(lista || []).filter((a) => !pick.includes(a.id)).map((a) => <option key={a.id} value={a.id}>{a.nombre} · {soles(a.precio)}</option>)}
            </select>
            {elegidos.length > 0 && <div className="prep-box"><Icon n="info" /><div>
              <b>{ayuno ? `Ven con ${ayuno} horas de ayuno` : 'No requiere ayuno'}</b>
              <small>{elegidos.map((a) => `${a.nombre}: ${a.preparacion.toLowerCase()}`).join(' · ')}</small></div></div>}
            {conOrden.length > 0 && <label className="check warn" style={{ marginTop: 12 }}><input type="checkbox" checked={orden} onChange={(e) => setOrden(e.target.checked)} />
              <span><b>Requiere orden médica:</b> {conOrden.map((a) => a.nombre).join(', ')}. Confirmo que tengo la orden y la llevaré el día de la cita.</span></label>}
            <label className="lbl" htmlFor="cMed" style={{ marginTop: 14 }}>Médico que te indicó los análisis <span className="muted">(opcional)</span></label>
            <input className="in" id="cMed" value={medico} onChange={(e) => setMedico(e.target.value)} maxLength={120} placeholder="Ej. Dr. Luis Condori" />
          </div>
          <div className="card blk"><h3><i>2</i>¿Dónde tomamos la muestra?</h3><div className="mode">
            <label className="opt"><input type="radio" name="mode" checked={modo === 'SEDE'} onChange={() => setModo('SEDE')} /><span><b>En la sede</b><small>Av. Circunvalación 245 · sin costo adicional</small></span></label>
            <label className="opt"><input type="radio" name="mode" checked={modo === 'DOMICILIO'} onChange={() => setModo('DOMICILIO')} /><span><b>A domicilio</b><small>S/ {RECARGO} adicionales</small></span></label>
          </div>
            {modo === 'DOMICILIO' && <div style={{ marginTop: 14 }}><label className="lbl" htmlFor="cDir">Dirección completa y referencia</label>
              <input className="in" id="cDir" value={direccion} onChange={(e) => setDireccion(e.target.value)} maxLength={200} placeholder="Jr. Los Incas 318, frente al parque" autoComplete="street-address" /></div>}
          </div>
          <div className="card blk"><h3><i>3</i>Fecha y hora</h3>
            <div className="days scroll">{dias.map((x, i) => { const c = diaCorto(x); return <button key={i} type="button" className={`day ${i === dia ? 'on' : ''}`} onClick={() => setDia(i)} aria-pressed={i === dia}><small>{i === 0 ? 'Hoy' : c.dia}</small><b>{c.num}</b><small>{c.mes}</small></button> })}</div>
            <p className="muted sm" style={{ margin: '-4px 0 10px' }}>Las horas tachadas ya no tienen cupo.</p>
            <div className="slots">{SLOTS.map((s) => <button key={s} type="button" className={`slot ${s === slot ? 'on' : ''}`} disabled={!ocupados || ocupados.includes(s)} title={ocupados?.includes(s) ? 'Sin cupo' : undefined} onClick={() => setSlot(s)} aria-pressed={s === slot}>{s}</button>)}</div>
            {lleno && <p className="warn-msg" style={{ marginTop: 12 }}>No quedan horas este día. Elige otra fecha.</p>}
          </div>
          <div className="card blk"><h3><i>4</i>¿Cómo vas a pagar?</h3><div className="mode">
            {Object.keys(METODOS).map((m) => { const off = info && !disponible(info, m); return (
              <label key={m} className={`opt opt-pay ${off ? 'dis' : ''}`}><input type="radio" name="pay" checked={metodo === m} disabled={off} onChange={() => setMetodo(m)} />
                <Marca m={m} /><span><b>{METODOS[m].nombre}</b><small>{off ? 'No disponible por ahora' : METODOS[m].detalle}</small></span></label>) })}
          </div>
            {metodo !== 'SEDE' && <p className="muted sm" style={{ marginTop: 12 }}>Al confirmar verás los datos para pagar. Después registras el número de operación y el personal lo confirma.</p>}
          </div>
        </div>
        <aside className="card sum"><h3>Resumen</h3>
          <ul>{elegidos.map((a) => <li key={a.id}><span>{a.nombre}</span><b>{soles(a.precio)}</b></li>)}{modo === 'DOMICILIO' && <li><span>Toma a domicilio</span><b>S/ {RECARGO}</b></li>}
            {!elegidos.length && <li className="muted"><span>Sin análisis</span></li>}</ul>
          <div className="muted sm"><Icon n="cal" style={{ width: 16, height: 16, verticalAlign: -3 }} /> {dc.dia} {dc.num} de {dc.mes} · {slot ? `${slot} a. m.` : 'elige una hora'}</div>
          <div className="muted sm" style={{ marginTop: 4 }}><Icon n="wallet" style={{ width: 16, height: 16, verticalAlign: -3 }} /> {metodo === 'SEDE' ? 'Pago en la sede' : `Pago con ${METODOS[metodo].nombre.toLowerCase().startsWith('transf') ? 'transferencia' : METODOS[metodo].nombre}`}</div>
          <div className="tot"><span className="muted">Total</span><span className="price"><small>S/</small>{total}</span></div>
          {error && <div className="err" style={{ display: 'block', marginBottom: 12 }} role="alert">{error}</div>}
          <button className="btn b-red" style={{ width: '100%' }} disabled={!pick.length || !slot || enviando} onClick={confirmar}>{enviando ? 'Reservando…' : 'Confirmar reserva'}</button>
          <p className="note" style={{ textAlign: 'center' }}>Recibirás la confirmación en {perfil.email}</p>
        </aside>
      </div>
    </>
  )
}
