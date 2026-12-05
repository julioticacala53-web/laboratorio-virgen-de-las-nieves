import { useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { HOME, useAuth } from '../../auth.jsx'
import { api } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Clave, { nivelClave } from '../../components/Clave.jsx'
import { LadoFoto } from './LadoFoto.jsx'

const VACIO = { nombres: '', apellidos: '', dni: '', fechaNacimiento: '', sexo: '', celular: '', email: '', password: '', aceptaTerminos: false }

export default function Registro() {
  const { perfil } = useAuth()
  const [f, setF] = useState(VACIO)
  const [clave2, setClave2] = useState('')
  const [error, setError] = useState('')
  const [listo, setListo] = useState('')
  const [cargando, setCargando] = useState(false)
  if (perfil) return <Navigate to={HOME[perfil.rol]} replace />
  const set = (k) => (e) => setF({ ...f, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })
  const soloNum = (k, n) => (e) => setF({ ...f, [k]: e.target.value.replace(/\D/g, '').slice(0, n) })
  const hoy = new Date()
  const maxNac = `${hoy.getFullYear() - 18}-${String(hoy.getMonth() + 1).padStart(2, '0')}-${String(hoy.getDate()).padStart(2, '0')}`

  const enviar = async (e) => {
    e.preventDefault(); setError('')
    if (f.password !== clave2) return setError('Las contraseñas no coinciden')
    if (nivelClave(f.password) < 2) return setError('Elige una contraseña más segura: al menos 8 caracteres con letras y números')
    setCargando(true)
    try {
      const r = await api('/auth/registro', { method: 'POST', body: { ...f, email: f.email.trim() } })
      setListo(r.mensaje); window.scrollTo(0, 0)
    } catch (err) { setError(err.message) } finally { setCargando(false) }
  }

  if (listo) return (
    <div className="wrap"><div className="card done" style={{ margin: '48px auto 80px', maxWidth: 620 }}>
      <div className="ico b"><Icon n="mail" /></div>
      <h1 className="h2">Revisa tu correo</h1>
      <p className="muted" style={{ marginTop: 10 }}>{listo}</p>
      <p className="sm" style={{ marginTop: 14 }}>Enviamos el enlace a <b>{f.email.trim().toLowerCase()}</b>. Vence en 24 horas.</p>
      <div style={{ marginTop: 22, display: 'flex', gap: 10, justifyContent: 'center', flexWrap: 'wrap' }}>
        <Link className="btn b-blue" to={`/ingresar?email=${encodeURIComponent(f.email.trim())}`}>Ir a ingresar</Link>
        <button className="btn b-line" onClick={async () => { const r = await api('/auth/reenviar', { method: 'POST', body: { email: f.email.trim() } }).catch((e) => ({ mensaje: e.message })); setListo(r.mensaje) }}>Reenviar enlace</button>
      </div>
    </div></div>
  )

  return (
    <div className="login reg">
      <LadoFoto titulo="Crea tu cuenta en 1 minuto" texto="Reserva citas, paga con Yape y recibe tus resultados validados en tu correo." img="/img/toma.jpg" />
      <div className="form"><form onSubmit={enviar} className={error ? 'shake' : ''} key={error}>
        <div><h1 className="h2">Crear cuenta</h1><p className="muted" style={{ marginTop: 6 }}>¿Ya tienes cuenta? <Link to="/ingresar" className="lnk">Ingresa aquí</Link></p></div>
        {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
        <div className="f2">
          <div><label className="lbl" htmlFor="rN">Nombres</label><input className="in" id="rN" value={f.nombres} onChange={set('nombres')} autoComplete="given-name" required maxLength={80} autoFocus /></div>
          <div><label className="lbl" htmlFor="rA">Apellidos</label><input className="in" id="rA" value={f.apellidos} onChange={set('apellidos')} autoComplete="family-name" required maxLength={80} /></div>
        </div>
        <div className="f2">
          <div><label className="lbl" htmlFor="rD">DNI</label><input className="in" id="rD" inputMode="numeric" value={f.dni} onChange={soloNum('dni', 8)} required pattern="[0-9]{8}" title="8 dígitos" placeholder="8 dígitos" /></div>
          <div><label className="lbl" htmlFor="rF">Fecha de nacimiento</label><input className="in" id="rF" type="date" value={f.fechaNacimiento} onChange={set('fechaNacimiento')} required min="1905-01-01" max={maxNac} autoComplete="bday" /></div>
        </div>
        <div className="f2">
          <div><span className="lbl" id="rS">Sexo</span>
            <div className="seg" role="radiogroup" aria-labelledby="rS">{[['F', 'Femenino'], ['M', 'Masculino']].map(([v, t]) => <label key={v} className={f.sexo === v ? 'on' : ''}><input type="radio" name="sexo" value={v} checked={f.sexo === v} onChange={set('sexo')} required />{t}</label>)}</div>
            <small className="muted xs">Se usa para los valores de referencia.</small></div>
          <div><label className="lbl" htmlFor="rC">Celular</label><input className="in" id="rC" inputMode="tel" value={f.celular} onChange={soloNum('celular', 9)} required pattern="9[0-9]{8}" title="9 dígitos, empieza con 9" placeholder="9XXXXXXXX" autoComplete="tel-national" /></div>
        </div>
        <div><label className="lbl" htmlFor="rE">Correo electrónico</label><input className="in" id="rE" type="email" inputMode="email" value={f.email} onChange={set('email')} required maxLength={120} autoComplete="email" placeholder="tucorreo@ejemplo.com" />
          <small className="muted xs">Te enviaremos un enlace para confirmarlo. Será tu usuario.</small></div>
        <Clave id="rP" label="Crea una contraseña" value={f.password} onChange={(v) => setF({ ...f, password: v })} medidor autoComplete="new-password" />
        <Clave id="rP2" label="Repite la contraseña" value={clave2} onChange={setClave2} autoComplete="new-password" />
        {clave2 && f.password !== clave2 && <small className="bad-txt">Las contraseñas no coinciden</small>}
        <label className="check"><input type="checkbox" checked={f.aceptaTerminos} onChange={set('aceptaTerminos')} required />
          <span>Autorizo el tratamiento de mis datos personales y de salud para la atención en el laboratorio, según la <Link to="/privacidad" target="_blank" className="lnk">política de protección de datos</Link> (Ley N° 29733).</span></label>
        <button className="btn b-red" style={{ width: '100%', minHeight: 50 }} disabled={cargando}>{cargando ? 'Creando cuenta…' : 'Crear mi cuenta'}</button>
        <p className="secure"><Icon n="lock" />Tu contraseña se guarda cifrada; nadie del laboratorio puede verla</p>
      </form></div>
    </div>
  )
}
