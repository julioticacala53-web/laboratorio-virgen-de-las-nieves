import { useEffect, useState } from 'react'
import { api, fechaHora } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'

const ACC = {
  LOGIN_OK: 'Ingreso', LOGIN_FALLIDO: 'Ingreso fallido', LOGIN_BLOQUEADO: 'Ingreso bloqueado', CUENTA_BLOQUEADA: 'Cuenta bloqueada', LOGOUT: 'Salida',
  REGISTRO: 'Registro de paciente', CORREO_VERIFICADO: 'Correo verificado', CLAVE_RESTABLECIDA: 'Contraseña restablecida', CLAVE_CAMBIADA: 'Contraseña cambiada',
  CUENTA_ACTIVADA: 'Cuenta activada', USUARIO_CREADO: 'Usuario creado', USUARIO_DESACTIVADO: 'Usuario desactivado', USUARIO_ACTIVADO: 'Usuario activado',
  CITA_RESERVADA: 'Cita reservada', CITA_CANCELADA: 'Cita cancelada', ESTADO_CAMBIADO: 'Cambio de estado', MEDICO_ASIGNADO: 'Médico asignado',
  RESULTADO_REGISTRADO: 'Resultado registrado', RESULTADO_CORREGIDO: 'Resultado corregido', RESULTADO_VALIDADO: 'Resultado validado', RESULTADO_DEVUELTO: 'Resultado devuelto',
  RESULTADO_CONSULTADO: 'Resultado consultado', PDF_DESCARGADO: 'PDF descargado', HISTORIAL_CONSULTADO: 'Historial consultado',
  PAGO_REPORTADO: 'Yape reportado', PAGO_CONFIRMADO: 'Pago confirmado', PAGO_RECHAZADO: 'Pago observado', PAGO_COBRADO_SEDE: 'Cobro en sede',
  CATALOGO_CREADO: 'Análisis creado', CATALOGO_EDITADO: 'Catálogo editado', YAPE_CONFIGURADO: 'Yape configurado', YAPE_QR_ACTUALIZADO: 'QR de Yape',
}
const ALERTA = ['LOGIN_FALLIDO', 'LOGIN_BLOQUEADO', 'CUENTA_BLOQUEADA', 'REGISTRO_DNI_DUPLICADO', 'CLAVE_CAMBIO_FALLIDO']

/** RF-01.3 / RNF-03: quién hizo cada acción, con verificación de la cadena de hashes. */
export default function Auditoria() {
  const [accion, setAccion] = useState('')
  const [q, setQ] = useState('')
  const [pag, setPag] = useState(0)
  const [d, setD] = useState(null)
  const [ver, setVer] = useState(null)
  const [verificando, setVerificando] = useState(false)
  useEffect(() => { const t = setTimeout(() => api(`/admin/auditoria?accion=${accion}&q=${encodeURIComponent(q)}&pagina=${pag}`).then(setD).catch(() => {}), 200); return () => clearTimeout(t) }, [accion, q, pag])
  const verificar = async () => { setVerificando(true); try { setVer(await api('/admin/auditoria/verificar')) } finally { setVerificando(false) } }
  return (
    <>
      <div className="mh"><div><h1 className="h2">Auditoría</h1><p>Registro permanente de cada acción. La base de datos impide modificar o borrar filas y cada una está encadenada con un hash SHA-256.</p></div>
        <button className="btn b-blue" onClick={verificar} disabled={verificando}><Icon n="shield" />{verificando ? 'Verificando…' : 'Verificar integridad'}</button></div>
      {ver && (ver.integra
        ? <div className="ok-msg" style={{ marginBottom: 16 }} role="status"><b>Cadena íntegra.</b> Se recalcularon {ver.registros} registros y ninguno fue alterado.</div>
        : <div className="err" style={{ display: 'block', marginBottom: 16 }} role="alert"><b>¡Alerta!</b> El registro #{ver.primerAlterado} fue alterado fuera del sistema.</div>)}
      <div className="card tcard"><div className="th2">
        <select className="in" style={{ maxWidth: 260 }} value={accion} onChange={(e) => { setAccion(e.target.value); setPag(0) }} aria-label="Filtrar por acción"><option value="">Todas las acciones</option>{Object.entries(ACC).map(([k, t]) => <option key={k} value={k}>{t}</option>)}</select>
        <form className="find" style={{ boxShadow: 'none', minWidth: 260 }} onSubmit={(e) => e.preventDefault()}><label><Icon n="search" /><input value={q} onChange={(e) => { setQ(e.target.value); setPag(0) }} placeholder="Correo, orden o detalle" aria-label="Buscar" /></label></form></div>
        <div className="tscroll"><table className="aud"><thead><tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th className="hide-s">Detalle</th><th className="hide-s">IP</th></tr></thead>
          <tbody>
            {!d && <tr><td colSpan={5} className="loading">Cargando…</td></tr>}
            {d?.contenido.map((a) => (
              <tr key={a.id}><td className="sm" style={{ whiteSpace: 'nowrap' }}>{fechaHora(a.fecha)}<div className="muted xs mono" title={a.hash}>#{a.id} · {a.hash.slice(0, 10)}…</div></td>
                <td className="sm">{a.usuarioEmail || <span className="muted">sistema</span>}</td>
                <td><span className={`st ${ALERTA.includes(a.accion) ? 'bad' : a.accion.startsWith('RESULTADO') || a.accion.startsWith('PDF') ? 'new' : 'ok'}`}>{ACC[a.accion] || a.accion}</span></td>
                <td className="hide-s sm">{a.detalle}</td><td className="hide-s xs muted mono">{a.ip}</td></tr>))}
          </tbody></table></div>
        {d && d.totalPaginas > 1 && <div className="pager"><button className="btn b-line sm-btn" disabled={pag === 0} onClick={() => setPag(pag - 1)}>‹ Anterior</button><span className="sm muted">Página {pag + 1} de {d.totalPaginas} · {d.total} registros</span><button className="btn b-line sm-btn" disabled={pag + 1 >= d.totalPaginas} onClick={() => setPag(pag + 1)}>Siguiente ›</button></div>}
      </div>
    </>
  )
}
