import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'

/** RF-07: recuperación sin que nadie del personal vea la contraseña. */
export default function Recuperar() {
  const [params] = useSearchParams()
  const [email, setEmail] = useState(params.get('email') || '')
  const [msg, setMsg] = useState('')
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)
  const enviar = async (e) => {
    e.preventDefault(); setError(''); setCargando(true)
    try { const r = await api('/auth/olvide', { method: 'POST', body: { email: email.trim() } }); setMsg(r.mensaje) }
    catch (err) { setError(err.message) } finally { setCargando(false) }
  }
  return (
    <div className="wrap narrow"><form className="card pad" onSubmit={enviar}>
      <div className="ico b" style={{ marginBottom: 14 }}><Icon n="lock" /></div>
      <h1 className="h2">¿Olvidaste tu contraseña?</h1>
      <p className="muted" style={{ margin: '8px 0 18px' }}>Escribe tu correo y te enviaremos un enlace para crear una nueva. Por seguridad, nadie del laboratorio puede ver ni cambiar tu contraseña.</p>
      {msg ? <div className="ok-msg" role="status">{msg}</div> : <>
        {error && <div className="err" style={{ display: 'block', marginBottom: 12 }} role="alert">{error}</div>}
        <label className="lbl" htmlFor="oE">Correo electrónico</label>
        <input className="in" id="oE" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required maxLength={120} autoComplete="email" autoFocus />
        <button className="btn b-blue" style={{ width: '100%', marginTop: 16 }} disabled={cargando}>{cargando ? 'Enviando…' : 'Enviar enlace'}</button></>}
      <p style={{ marginTop: 18, textAlign: 'center' }}><Link to="/ingresar" className="lnk">Volver a ingresar</Link></p>
    </form></div>
  )
}
