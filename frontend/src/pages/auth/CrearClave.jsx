import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { HOME, useAuth } from '../../auth.jsx'
import { api } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Clave, { nivelClave } from '../../components/Clave.jsx'

/** Sirve para /restablecer (olvidé mi contraseña) y /activar (invitación a médicos y personal). */
export default function CrearClave({ invitacion }) {
  const [params] = useSearchParams()
  const [token] = useState(() => { const t = params.get('token'); if (t) window.history.replaceState(null, '', window.location.pathname); return t })
  const [p1, setP1] = useState('')
  const [p2, setP2] = useState('')
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(false)
  const { setPerfil } = useAuth()
  const nav = useNavigate()

  const enviar = async (e) => {
    e.preventDefault(); setError('')
    if (p1 !== p2) return setError('Las contraseñas no coinciden')
    if (nivelClave(p1) < 2) return setError('Elige una contraseña más segura: al menos 8 caracteres con letras y números')
    setCargando(true)
    try {
      const pf = await api('/auth/crear-clave', { method: 'POST', body: { token, password: p1 } })
      if (pf) { setPerfil(pf); nav(HOME[pf.rol], { replace: true }) } else nav('/ingresar', { replace: true })
    } catch (err) { setError(err.message); setCargando(false) }
  }
  if (!token) return (
    <div className="wrap narrow"><div className="card pad"><h1 className="h2">Enlace incompleto</h1>
      <p className="muted" style={{ marginTop: 8 }}>Abre el enlace directamente desde el correo o solicita uno nuevo.</p>
      <Link className="btn b-blue" style={{ marginTop: 18 }} to="/recuperar">Solicitar enlace</Link></div></div>
  )
  return (
    <div className="wrap narrow"><form className="card pad" onSubmit={enviar} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
      <div className="ico b"><Icon n={invitacion ? 'shield' : 'lock'} /></div>
      <div><h1 className="h2">{invitacion ? 'Activa tu cuenta' : 'Crea una nueva contraseña'}</h1>
        <p className="muted" style={{ marginTop: 8 }}>{invitacion ? 'Bienvenido al portal del laboratorio. Crea tu contraseña personal: nadie más la conocerá.' : 'Al guardarla, cerraremos tu sesión en otros dispositivos.'}</p></div>
      {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
      <Clave id="cP1" label="Nueva contraseña" value={p1} onChange={setP1} medidor autoComplete="new-password" autoFocus />
      <Clave id="cP2" label="Repite la contraseña" value={p2} onChange={setP2} autoComplete="new-password" />
      <button className="btn b-blue" disabled={cargando}>{cargando ? 'Guardando…' : invitacion ? 'Activar mi cuenta' : 'Guardar contraseña'}</button>
    </form></div>
  )
}
