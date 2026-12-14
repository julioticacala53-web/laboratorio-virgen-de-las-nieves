import { useEffect, useState } from 'react'
import { useAuth } from '../auth.jsx'
import { ROLES, api, fecha, fechaHora } from '../api.js'
import { Icon } from '../components/Icon.jsx'
import Clave, { nivelClave } from '../components/Clave.jsx'
import { useToast } from '../components/Toast.jsx'

const ACC = { LOGIN_OK: 'Ingresaste', LOGIN_FALLIDO: 'Intento de ingreso fallido', LOGIN_BLOQUEADO: 'Ingreso bloqueado', CUENTA_BLOQUEADA: 'Cuenta bloqueada temporalmente', LOGOUT: 'Cerraste sesión',
  CLAVE_CAMBIADA: 'Cambiaste tu contraseña', CLAVE_RESTABLECIDA: 'Restableciste tu contraseña', CORREO_VERIFICADO: 'Confirmaste tu correo', REGISTRO: 'Creaste tu cuenta', CUENTA_ACTIVADA: 'Activaste tu cuenta',
  SESIONES_CERRADAS: 'Cerraste las demás sesiones', DATOS_ACTUALIZADOS: 'Actualizaste tus datos', DATOS_EXPORTADOS: 'Descargaste tus datos', RECUPERACION_SOLICITADA: 'Pediste recuperar tu contraseña', CLAVE_CAMBIO_FALLIDO: 'Intento de cambio de clave fallido' }

export default function Cuenta() {
  const { perfil, setPerfil } = useAuth()
  const toast = useToast()
  const [cel, setCel] = useState(perfil.celular || '')
  const [act, setAct] = useState(null)
  const [c1, setC1] = useState(''); const [c2, setC2] = useState(''); const [c3, setC3] = useState('')
  const [error, setError] = useState('')
  useEffect(() => { api('/cuenta/actividad').then(setAct).catch(() => setAct([])) }, [])

  const guardarCel = async (e) => { e.preventDefault(); try { setPerfil(await api('/cuenta/datos', { method: 'PUT', body: { celular: cel } })); toast('Celular actualizado') } catch (err) { toast(err.message) } }
  const cambiar = async (e) => {
    e.preventDefault(); setError('')
    if (c2 !== c3) return setError('Las contraseñas nuevas no coinciden')
    if (nivelClave(c2) < 2) return setError('Elige una contraseña más segura')
    try { await api('/cuenta/clave', { method: 'POST', body: { actual: c1, nueva: c2 } }); setC1(''); setC2(''); setC3(''); toast('Contraseña cambiada. Cerramos tus otras sesiones.') }
    catch (err) { setError(err.message) }
  }
  const cerrarOtras = async () => { try { const r = await api('/cuenta/cerrar-sesiones', { method: 'POST' }); toast(r.mensaje) } catch (e) { toast(e.message) } }
  const descargar = async () => {
    try {
      // PDF legible (antes era un JSON técnico que nadie entendía)
      const r = await fetch('/api/cuenta/mis-datos/pdf', { credentials: 'same-origin' })
      if (!r.ok) throw new Error('No se pudo generar el documento. Inténtalo de nuevo.')
      const url = URL.createObjectURL(await r.blob())
      const a = document.createElement('a'); a.href = url; a.download = `mis-datos-${new Date().toISOString().slice(0, 10)}.pdf`; a.click()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (e) { toast(e.message) }
  }

  return (
    <>
      <div className="mh"><div><h1 className="h2">Mi cuenta</h1><p>Tus datos, tu contraseña y la seguridad de tu cuenta.</p></div></div>
      <div className="g2">
        <div className="card pad">
          <h3 style={{ marginBottom: 14 }}>Mis datos</h3>
          <dl className="datos">
            <div><dt>Nombre</dt><dd>{perfil.nombre}</dd></div>
            <div><dt>Correo (usuario)</dt><dd>{perfil.email}</dd></div>
            <div><dt>Tipo de cuenta</dt><dd>{ROLES[perfil.rol]}</dd></div>
            {perfil.dni && <div><dt>DNI</dt><dd>{perfil.dni}</dd></div>}
            {perfil.fechaNacimiento && <div><dt>Nacimiento</dt><dd>{fecha(perfil.fechaNacimiento + 'T12:00')}</dd></div>}
            {perfil.cmp && <div><dt>CMP · RNE</dt><dd>{perfil.cmp}{perfil.rne ? ` · ${perfil.rne}` : ''}</dd></div>}
            {perfil.especialidad && <div><dt>Especialidad</dt><dd>{perfil.especialidad}</dd></div>}
            {perfil.cargo && <div><dt>Cargo</dt><dd>{perfil.cargo}{perfil.colegiatura ? ` · ${perfil.colegiatura}` : ''}</dd></div>}
          </dl>
          <form onSubmit={guardarCel} className="inline-f"><div style={{ flex: 1 }}><label className="lbl" htmlFor="cc">Celular</label>
            <input className="in" id="cc" inputMode="tel" value={cel} onChange={(e) => setCel(e.target.value.replace(/\D/g, '').slice(0, 9))} pattern="9[0-9]{8}" required title="9 dígitos" /></div>
            <button className="btn b-line" disabled={cel === (perfil.celular || '')}>Guardar</button></form>
          <p className="note">Para corregir tu nombre o DNI acércate a la sede con tu documento (así nadie puede suplantarte).</p>
        </div>
        <form className="card pad" onSubmit={cambiar} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          <h3>Cambiar contraseña</h3>
          {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
          <Clave id="k1" label="Contraseña actual" value={c1} onChange={setC1} />
          <Clave id="k2" label="Nueva contraseña" value={c2} onChange={setC2} medidor autoComplete="new-password" />
          <Clave id="k3" label="Repite la nueva" value={c3} onChange={setC3} autoComplete="new-password" />
          <button className="btn b-blue">Cambiar contraseña</button>
        </form>
      </div>
      <div className="g2">
        <div className="card tcard"><div className="th2"><h3>Actividad reciente</h3><button className="btn b-line sm-btn" onClick={cerrarOtras}><Icon n="out" />Cerrar otras sesiones</button></div>
          <ul className="act">{!act && <li className="loading">Cargando…</li>}
            {act?.map((a, i) => <li key={i} className={a.accion.includes('FALLIDO') || a.accion.includes('BLOQUEAD') ? 'bad' : ''}><b>{ACC[a.accion] || a.accion}</b><small>{fechaHora(a.fecha)} · IP {a.ip}</small></li>)}</ul></div>
        <div className="card pad">
          <h3 style={{ marginBottom: 8 }}>Tus datos personales</h3>
          <p className="sm muted">Según la Ley N° 29733 puedes acceder a toda la información que guardamos de ti. Se descarga en un PDF fácil de leer.</p>
          <button className="btn b-line" style={{ marginTop: 14 }} onClick={descargar}><Icon n="dl" />Descargar mis datos</button>
          <p className="note">Si notas una actividad que no reconoces, cambia tu contraseña y llámanos al (051) 32 1450.</p>
        </div>
      </div>
    </>
  )
}
