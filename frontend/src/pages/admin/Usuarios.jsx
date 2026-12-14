import { useCallback, useEffect, useState } from 'react'
import { api, hace } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Modal from '../../components/Modal.jsx'
import { useToast } from '../../components/Toast.jsx'

const VACIO = { rol: 'MEDICO', nombres: '', apellidos: '', dni: '', email: '', celular: '', sexo: '', cmp: '', rne: '', especialidad: '', cargo: '', colegiatura: '' }
const ESPECIALIDADES = ['Medicina General', 'Medicina Interna', 'Medicina Familiar', 'Cardiología', 'Endocrinología', 'Gastroenterología', 'Ginecología y Obstetricia', 'Nefrología', 'Neumología', 'Pediatría', 'Reumatología', 'Hematología', 'Infectología', 'Urología', 'Geriatría', 'Patología Clínica']
const CARGOS = ['Tecnólogo médico', 'Técnico de laboratorio', 'Biólogo', 'Químico farmacéutico', 'Recepción y caja', 'Médico patólogo clínico']
const CUENTA = { ACTIVA: ['Activa', 'ok'], INVITADA: ['Invitación enviada', 'wait'], POR_VERIFICAR: ['Sin verificar', 'wait'], BLOQUEADA: ['Bloqueada', 'bad'] }
const ROL = { MEDICO: 'Médico', PERSONAL: 'Personal', ADMIN: 'Administrador', PACIENTE: 'Paciente' }

/** Lista desplegable con opción «Otra…» que abre un campo para escribirla. */
function Lista({ id, etiqueta, opciones, valor, onCambio, otra, media }) {
  const [libre, setLibre] = useState(!!valor && !opciones.includes(valor))
  return (
    <div className={media ? '' : 'full'}>
      <label className="lbl" htmlFor={id}>{etiqueta}</label>
      <select className="in" id={id} required={!libre} value={libre ? '__otra' : valor}
        onChange={(e) => { if (e.target.value === '__otra') { setLibre(true); onCambio('') } else { setLibre(false); onCambio(e.target.value) } }}>
        <option value="" disabled>Selecciona…</option>
        {opciones.map((o) => <option key={o} value={o}>{o}</option>)}
        <option value="__otra">{otra}…</option>
      </select>
      {libre && <input className="in" style={{ marginTop: 8 }} aria-label={otra} value={valor} onChange={(e) => onCambio(e.target.value)} required maxLength={80} placeholder={`Escribe ${otra.toLowerCase()}`} autoFocus />}
    </div>
  )
}

/** Registro de médicos y personal. El sistema envía una invitación: el admin nunca conoce sus contraseñas. */
export default function Usuarios() {
  const toast = useToast()
  const [rol, setRol] = useState('')
  const [q, setQ] = useState('')
  const [lista, setLista] = useState(null)
  const [form, setForm] = useState(null)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [correo, setCorreo] = useState(null)
  const cargar = useCallback(() => api(`/admin/usuarios?rol=${rol}&q=${encodeURIComponent(q)}`).then(setLista).catch((e) => toast(e.message)), [rol, q, toast])
  useEffect(() => { const t = setTimeout(cargar, 200); return () => clearTimeout(t) }, [cargar])

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })
  const num = (k, n) => (e) => setForm({ ...form, [k]: e.target.value.replace(/\D/g, '').slice(0, n) })
  const crear = async (e) => {
    e.preventDefault(); setError(''); setEnviando(true)
    try { const u = await api('/admin/usuarios', { method: 'POST', body: form }); toast(`Invitación enviada a ${u.email}`); setForm(null); cargar() }
    catch (err) { setError(err.message) } finally { setEnviando(false) }
  }
  const activo = async (u) => { try { await api(`/admin/usuarios/${u.id}/activo`, { method: 'PATCH', body: { activo: !u.activo } }); toast(u.activo ? 'Cuenta desactivada y sesiones cerradas' : 'Cuenta reactivada'); cargar() } catch (e) { toast(e.message) } }
  const reverificar = async (u) => { try { await api(`/admin/usuarios/${u.id}/verificacion`, { method: 'POST' }); toast(`Correo de confirmación reenviado a ${u.email}`) } catch (e) { toast(e.message) } }
  const confirmar = async (u) => { try { await api(`/admin/usuarios/${u.id}/verificacion-manual`, { method: 'POST' }); toast(`Cuenta de ${u.nombre} confirmada`); cargar() } catch (e) { toast(e.message) } }
  const corregir = async (e) => {
    e.preventDefault(); setError(''); setEnviando(true)
    try { const u = await api(`/admin/usuarios/${correo.id}/correo`, { method: 'PATCH', body: { email: correo.email.trim() } }); toast(`Correo corregido. Confirmación enviada a ${u.email}`); setCorreo(null); cargar() }
    catch (e2) { setError(e2.message) } finally { setEnviando(false) }
  }
  const reinvitar = async (u) => { try { await api(`/admin/usuarios/${u.id}/invitacion`, { method: 'POST' }); toast('Invitación reenviada') } catch (e) { toast(e.message) } }

  return (
    <>
      <div className="mh"><div><h1 className="h2">Médicos y personal</h1><p>Registra a los profesionales. Cada uno recibe un correo para crear su propia contraseña.</p></div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <button className="btn b-red" onClick={() => { setForm(VACIO); setError('') }}><Icon n="plus" />Registrar médico</button>
          <button className="btn b-line" onClick={() => { setForm({ ...VACIO, rol: 'PERSONAL' }); setError('') }}><Icon n="plus" />Registrar personal</button></div></div>
      <div className="card tcard"><div className="th2">
        <div className="seg-w">{[['', 'Todos'], ['MEDICO', 'Médicos'], ['PERSONAL', 'Personal'], ['ADMIN', 'Administradores'], ['PACIENTE', 'Pacientes']].map(([k, t]) => <button key={k} className={`chip ${rol === k ? 'on' : ''}`} onClick={() => setRol(k)}>{t}</button>)}</div>
        <form className="find" style={{ boxShadow: 'none', minWidth: 260 }} onSubmit={(e) => e.preventDefault()}><label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Nombre, DNI, CMP o correo" aria-label="Buscar" /></label></form></div>
        <div className="tscroll"><table><thead><tr><th>Profesional</th><th className="hide-s">Registro</th><th className="hide-s">Último acceso</th><th>Cuenta</th><th /></tr></thead>
          <tbody>
            {!lista && <tr><td colSpan={5} className="loading">Cargando…</td></tr>}
            {lista?.length === 0 && <tr><td colSpan={5} className="loading">Sin resultados.</td></tr>}
            {lista?.map((u) => (
              <tr key={u.id} className={u.activo ? '' : 'off'}>
                <td><b>{u.nombre}</b><div className="muted sm">{ROL[u.rol]} · {u.email}</div></td>
                <td className="hide-s sm">{u.rol === 'PACIENTE' ? <>DNI {u.dni || '—'}<div className="muted">{u.celular ? `Cel. ${u.celular}` : ''}</div></> : u.rol === 'MEDICO' ? <>CMP {u.cmp}{u.rne ? ` · RNE ${u.rne}` : ''}<div className="muted">{u.especialidad}</div></> : <>{u.cargo}<div className="muted">{u.colegiatura || `DNI ${u.dni || '—'}`}</div></>}</td>
                <td className="hide-s sm muted">{u.ultimoAcceso ? hace(u.ultimoAcceso) : 'Nunca'}</td>
                <td>{!u.activo ? <span className="st bad">Desactivada</span> : <span className={`st ${CUENTA[u.cuenta][1]}`}>{CUENTA[u.cuenta][0]}</span>}</td>
                <td className="num"><span className="acts-row">
                  {u.rol === 'PACIENTE' && u.cuenta === 'POR_VERIFICAR' && u.activo && <>
                    <button className="btn b-ghost sm-btn" onClick={() => reverificar(u)}>Reenviar</button>
                    <button className="btn b-ghost sm-btn" onClick={() => { setCorreo({ id: u.id, nombre: u.nombre, anterior: u.email, email: u.email }); setError('') }}>Corregir correo</button>
                    <button className="btn b-ghost sm-btn" onClick={() => confirmar(u)}>Confirmar</button></>}
                  {u.cuenta === 'INVITADA' && u.activo && <button className="btn b-ghost sm-btn" onClick={() => reinvitar(u)}>Reenviar</button>}
                  <button className="btn b-line sm-btn" onClick={() => activo(u)}>{u.activo ? 'Desactivar' : 'Activar'}</button></span></td></tr>))}
          </tbody></table></div></div>

      {correo && <Modal titulo={`Corregir el correo de ${correo.nombre}`} onClose={() => setCorreo(null)} ancho={520}>
        <form onSubmit={corregir} style={{ display: 'grid', gap: 14 }}>
          <p className="sm muted">Se registró con <b>{correo.anterior}</b>. Escribe el correo correcto: le enviaremos ahí el enlace de confirmación.</p>
          {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
          <div><label className="lbl" htmlFor="cC">Correo correcto</label>
            <input className="in" id="cC" type="email" value={correo.email} onChange={(e) => setCorreo({ ...correo, email: e.target.value })} required maxLength={120} autoFocus /></div>
          <button className="btn b-blue" disabled={enviando}>{enviando ? 'Guardando…' : 'Guardar y enviar confirmación'}</button>
        </form></Modal>}

      {form && <Modal titulo={form.rol === 'MEDICO' ? 'Registrar médico especialista' : 'Registrar personal del laboratorio'} onClose={() => setForm(null)} ancho={640}>
        <form onSubmit={crear} className="fgrid">
          {error && <div className="err full" style={{ display: 'block' }} role="alert">{error}</div>}
          <div><label className="lbl" htmlFor="uN">Nombres</label><input className="in" id="uN" value={form.nombres} onChange={set('nombres')} required maxLength={80} /></div>
          <div><label className="lbl" htmlFor="uA">Apellidos</label><input className="in" id="uA" value={form.apellidos} onChange={set('apellidos')} required maxLength={80} /></div>
          <div><label className="lbl" htmlFor="uD">DNI</label><input className="in" id="uD" inputMode="numeric" value={form.dni} onChange={num('dni', 8)} required pattern="[0-9]{8}" title="8 dígitos" placeholder="8 dígitos" data-aviso="El DNI solo lleva números (8 dígitos)" /></div>
          <div><span className="lbl">Sexo</span><div className="seg">{[['F', 'Femenino'], ['M', 'Masculino']].map(([v, t]) => <label key={v} className={form.sexo === v ? 'on' : ''}><input type="radio" name="usx" value={v} checked={form.sexo === v} onChange={set('sexo')} required />{t}</label>)}</div></div>
          <div><label className="lbl" htmlFor="uE">Correo (será su usuario)</label><input className="in" id="uE" type="email" value={form.email} onChange={set('email')} required maxLength={120} /></div>
          <div><label className="lbl" htmlFor="uC">Celular</label><input className="in" id="uC" inputMode="tel" value={form.celular} onChange={num('celular', 9)} pattern="9[0-9]{8}" title="9 dígitos que empiezan con 9" placeholder="9XXXXXXXX" data-aviso="El celular solo lleva números (9 dígitos)" /></div>
          {form.rol === 'MEDICO' ? <>
            <div><label className="lbl" htmlFor="uCmp">N° de colegiatura CMP</label><input className="in" id="uCmp" inputMode="numeric" value={form.cmp} onChange={num('cmp', 6)} required pattern="[0-9]{4,6}" title="De 4 a 6 dígitos" placeholder="Ej. 045218" data-aviso="Escribe solo el número del CMP, sin letras" /><small className="muted xs">Colegio Médico del Perú</small></div>
            <div><label className="lbl" htmlFor="uRne">N° RNE <span className="muted">(si es especialista)</span></label><input className="in" id="uRne" inputMode="numeric" value={form.rne} onChange={num('rne', 6)} pattern="[0-9]{3,6}" title="De 3 a 6 dígitos" placeholder="Ej. 23145" data-aviso="Escribe solo el número del RNE, sin letras" /><small className="muted xs">Registro Nacional de Especialista</small></div>
            <Lista id="uEsp" etiqueta="Especialidad" opciones={ESPECIALIDADES} valor={form.especialidad} onCambio={(v) => setForm({ ...form, especialidad: v })} otra="Otra especialidad" />
          </> : <>
            <Lista id="uCg" etiqueta="Cargo" opciones={CARGOS} valor={form.cargo} onCambio={(v) => setForm({ ...form, cargo: v })} otra="Otro cargo" media />
            <div><label className="lbl" htmlFor="uCol">Colegiatura <span className="muted">(opcional)</span></label><input className="in" id="uCol" value={form.colegiatura} onChange={set('colegiatura')} maxLength={12} placeholder="CTMP 12345" pattern="[A-Za-z]{2,5} ?[0-9]{3,7}" title="Siglas y número, ej. CTMP 12345" /></div>
            <div className="full"><label className="check"><input type="checkbox" checked={form.rol === 'ADMIN'} onChange={(e) => setForm({ ...form, rol: e.target.checked ? 'ADMIN' : 'PERSONAL' })} /><span>Darle permisos de <b>administrador</b> (gestiona usuarios, catálogo y auditoría)</span></label></div>
          </>}
          <p className="note full"><Icon n="mail" style={{ width: 16, height: 16, verticalAlign: -3 }} /> Le llegará una invitación válida por 72 horas para crear su contraseña. Nadie más la conocerá.</p>
          <div className="modal-acts full"><button className="btn b-red" disabled={enviando}>{enviando ? 'Registrando…' : 'Registrar y enviar invitación'}</button></div>
        </form>
      </Modal>}
    </>
  )
}
