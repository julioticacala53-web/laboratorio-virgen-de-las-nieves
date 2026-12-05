import { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'

/** Destino del enlace de confirmación de correo. */
export default function Confirmar() {
  const [params] = useSearchParams()
  const [estado, setEstado] = useState('cargando')
  const [msg, setMsg] = useState('')
  const hecho = useRef(false)
  useEffect(() => {
    if (hecho.current) return
    hecho.current = true
    const t = params.get('token')
    if (!t) { setEstado('error'); setMsg('El enlace está incompleto.'); return }
    window.history.replaceState(null, '', '/confirmar')   // el token no queda en el historial
    api('/auth/verificar', { method: 'POST', body: { token: t } })
      .then((r) => { setEstado('ok'); setMsg(r.mensaje) })
      .catch((e) => { setEstado('error'); setMsg(e.message) })
  }, [params])
  return (
    <div className="wrap"><div className="card done" style={{ margin: '48px auto 80px', maxWidth: 560 }}>
      {estado === 'cargando' && <p className="loading">Confirmando tu correo…</p>}
      {estado === 'ok' && <><div className="ico g"><Icon n="check" /></div><h1 className="h2">¡Cuenta activada!</h1><p className="muted" style={{ marginTop: 8 }}>{msg}</p>
        <div style={{ marginTop: 22 }}><Link className="btn b-blue" to="/ingresar?confirmado=1">Ingresar</Link></div></>}
      {estado === 'error' && <><div className="ico r"><Icon n="x" /></div><h1 className="h2">No pudimos confirmar</h1><p className="muted" style={{ marginTop: 8 }}>{msg}</p>
        <p className="sm" style={{ marginTop: 10 }}>Ingresa con tu correo y contraseña: te ofreceremos enviarte un enlace nuevo.</p>
        <div style={{ marginTop: 22 }}><Link className="btn b-blue" to="/ingresar">Ir a ingresar</Link></div></>}
    </div></div>
  )
}
