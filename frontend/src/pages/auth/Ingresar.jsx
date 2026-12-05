import { useState } from 'react'
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom'
import { HOME, useAuth } from '../../auth.jsx'
import { api } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Clave from '../../components/Clave.jsx'
import { LadoFoto } from './LadoFoto.jsx'

export default function Ingresar() {
  const { perfil, login } = useAuth()
  const nav = useNavigate()
  const [params] = useSearchParams()
  const [email, setEmail] = useState(params.get('email') || '')
  const [p, setP] = useState('')
  const [error, setError] = useState('')
  const [sinVerificar, setSinVerificar] = useState(false)
  const [aviso, setAviso] = useState('')
  const [cargando, setCargando] = useState(false)
  const next = params.get('next')
  if (perfil) return <Navigate to={next?.startsWith('/') && !next.startsWith('//') ? next : HOME[perfil.rol]} replace />

  const enviar = async (e) => {
    e.preventDefault(); setError(''); setAviso(''); setSinVerificar(false); setCargando(true)
    try {
      const pf = await login(email.trim(), p)
      nav(next?.startsWith('/') && !next.startsWith('//') ? next : HOME[pf.rol], { replace: true })
    } catch (err) {
      if (err.message === 'NO_VERIFICADO') { setSinVerificar(true) } else setError(err.message)
      setCargando(false)
    }
  }
  const reenviar = async () => {
    try { const r = await api('/auth/reenviar', { method: 'POST', body: { email: email.trim() } }); setAviso(r.mensaje); setSinVerificar(false) }
    catch (e) { setError(e.message) }
  }

  return (
    <div className="login">
      <LadoFoto titulo="Un solo acceso para todos" texto="Ingresa con tu correo y tu contraseña. El sistema te lleva a tu espacio." />
      <div className="form"><form onSubmit={enviar} className={error ? 'shake' : ''} key={error} noValidate={false}>
        <div><h1 className="h2">Ingresar</h1><p className="muted" style={{ marginTop: 6 }}>¿Aún no tienes cuenta? <Link to="/registro" className="lnk">Regístrate gratis</Link></p></div>
        {params.get('confirmado') && <div className="ok-msg" role="status">¡Tu correo está confirmado! Ya puedes ingresar.</div>}
        {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
        {sinVerificar && <div className="warn-msg" role="alert"><b>Falta confirmar tu correo.</b> Abre el enlace que te enviamos al registrarte. <button type="button" className="link" onClick={reenviar}>Enviarme otro enlace</button></div>}
        {aviso && <div className="ok-msg" role="status">{aviso}</div>}
        <div><label className="lbl" htmlFor="lU">Correo electrónico</label>
          <input className="in" id="lU" type="email" inputMode="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="username" autoFocus required maxLength={120} placeholder="tucorreo@ejemplo.com" /></div>
        <Clave id="lP" value={p} onChange={setP} />
        <button className="btn b-blue" style={{ width: '100%', minHeight: 50 }} disabled={cargando}>{cargando ? 'Ingresando…' : 'Ingresar'}</button>
        <Link to={`/recuperar${email ? `?email=${encodeURIComponent(email)}` : ''}`} className="link" style={{ textAlign: 'center' }}>¿Olvidaste tu contraseña?</Link>
        <p className="secure"><Icon n="shield" />Conexión cifrada · tus resultados solo los ves tú y tu médico</p>
      </form></div>
    </div>
  )
}
