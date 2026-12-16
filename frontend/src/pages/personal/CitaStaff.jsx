import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ESTADOS, PAGOS, api, fecha, hora, soles } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Modal from '../../components/Modal.jsx'
import Seguimiento from '../../components/Seguimiento.jsx'
import { useToast } from '../../components/Toast.jsx'
import { etiquetaPago } from '../../components/MetodoPago.jsx'

/** Acción principal según el estado de la muestra. */
export function Accion({ c, onCambio, compacto }) {
  const toast = useToast()
  const nav = useNavigate()
  const [modal, setModal] = useState(null)
  const [nota, setNota] = useState('')
  const [enviando, setEnviando] = useState(false)
  const cambiar = async (estado, extra = {}) => {
    setEnviando(true)
    try { const r = await api(`/personal/citas/${c.id}/estado`, { method: 'PATCH', body: { estado, cobroEnSede: false, ...extra } }); toast(`${ESTADOS[estado][0]}${r.codigoMuestra && estado === 'RECIBIDA' ? ` · ${r.codigoMuestra}` : ''}`); setModal(null); setNota(''); onCambio?.(r) }
    catch (e) { toast(e.message) } finally { setEnviando(false) }
  }
  const cls = `btn ${compacto ? 'sm-btn' : ''}`
  let btn = null
  if (c.estado === 'PENDIENTE') btn = <button className={`${cls} b-blue`} onClick={() => (c.pago.estado === 'CONFIRMADO' ? cambiar('RECIBIDA') : setModal('cobro'))}><Icon n="check" />Recibir muestra</button>
  if (c.estado === 'RECIBIDA') btn = <button className={`${cls} b-blue`} onClick={() => cambiar('EN_ANALISIS')} disabled={enviando}><Icon n="micro" />Iniciar análisis</button>
  if (c.estado === 'EN_ANALISIS') btn = <button className={`${cls} b-red`} onClick={() => nav(`/personal/laboratorio?cita=${c.id}`)}><Icon n="edit" />Cargar resultados</button>
  if (c.estado === 'EN_VALIDACION') btn = <button className={`${cls} b-red`} onClick={() => nav(`/personal/laboratorio?cita=${c.id}`)}><Icon n="shield" />Validar</button>
  if (c.estado === 'PUBLICADA') btn = <Link className={`${cls} b-ghost`} to={`/resultados/${c.id}`}>Ver informe</Link>
  return (
    <>
      <span className="acts-row">{btn}{c.estado === 'PENDIENTE' && <button className={`${cls} b-line`} onClick={() => setModal('cancelar')} aria-label="Cancelar cita"><Icon n="x" />{compacto ? '' : 'Cancelar'}</button>}</span>
      {modal === 'cobro' && <Modal titulo="Recibir muestra" onClose={() => setModal(null)}>
        <p>El pago de <b>{c.paciente}</b> no está confirmado{c.pago.estado === 'POR_CONFIRMAR' ? ' (hay un pago en línea por revisar en Pagos)' : ''}.</p>
        <div className="cobro"><span>Cobrar en sede</span><b>{soles(c.total)}</b></div>
        <div className="modal-acts"><button className="btn b-blue" disabled={enviando} onClick={() => cambiar('RECIBIDA', { cobroEnSede: true })}>Cobré {soles(c.total)} y recibo la muestra</button>
          <button className="btn b-line" onClick={() => setModal(null)}>Volver</button></div></Modal>}
      {modal === 'cancelar' && <Modal titulo={`Cancelar cita ${c.codigo}`} onClose={() => setModal(null)}>
        <label className="lbl" htmlFor="mot">Motivo (se enviará al paciente)</label>
        <input className="in" id="mot" value={nota} onChange={(e) => setNota(e.target.value)} maxLength={300} placeholder="Ej. El paciente no asistió" />
        <div className="modal-acts"><button className="btn b-red" disabled={!nota.trim() || enviando} onClick={() => cambiar('CANCELADA', { nota })}>Cancelar cita</button></div></Modal>}
    </>
  )
}

/** Ficha completa de una cita para el personal: trazabilidad, pago y asignación de médico. */
export function FichaCita({ id, onClose, onCambio }) {
  const toast = useToast()
  const [c, setC] = useState(null)
  const [medicos, setMedicos] = useState([])
  useEffect(() => {
    api(`/personal/citas/${id}`).then(setC).catch((e) => toast(e.message))
    api('/personal/medicos').then(setMedicos).catch(() => {})
  }, [id, toast])
  const asignar = async (medicoId) => {
    try { const r = await api(`/personal/citas/${id}/medico`, { method: 'PATCH', body: { medicoId: medicoId ? Number(medicoId) : null } }); setC(r); toast(medicoId ? 'Médico asignado y notificado' : 'Asignación retirada'); onCambio?.() }
    catch (e) { toast(e.message) }
  }
  return (
    <Modal titulo={c ? `Orden ${c.codigo}` : 'Orden'} onClose={onClose} ancho={680}>
      {!c ? <p className="loading">Cargando…</p> : <>
        <div className="ficha">
          <div><small>Paciente</small><b>{c.paciente}</b><span>DNI {c.dniPaciente} · {c.celularPaciente}</span></div>
          <div><small>Cita</small><b>{fecha(c.fechaHora)} · {hora(c.fechaHora)}</b><span>{c.modalidad === 'SEDE' ? 'Sede' : `Domicilio: ${c.direccion}`}</span></div>
          <div><small>Análisis</small><b>{c.analisis.map((a) => a.nombre).join(', ')}</b><span>{c.tieneOrden ? 'Con orden médica' : 'Sin orden médica'}{c.medicoSolicitante ? ` · Indicó: ${c.medicoSolicitante}` : ''}</span></div>
          <div><small>Pago</small><b>{soles(c.total)} · <span className={`st ${PAGOS[c.pago.estado][1]}`}>{PAGOS[c.pago.estado][0]}</span></b><span>{etiquetaPago(c.pago)}{c.pago.revisadoPor ? ` · ${c.pago.revisadoPor}` : ''}</span></div>
        </div>
        <label className="lbl" htmlFor="asg" style={{ marginTop: 16 }}>Médico con acceso al caso (RF-06)</label>
        <select className="in" id="asg" value={c.medicoId || ''} onChange={(e) => asignar(e.target.value)} disabled={c.estado === 'CANCELADA'}>
          <option value="">Sin asignar</option>
          {medicos.map((m) => <option key={m.id} value={m.id}>{m.nombre} · {m.especialidad} · CMP {m.cmp}</option>)}
        </select>
        <h3 style={{ margin: '20px 0 10px', fontSize: 16 }}>Trazabilidad de la muestra{c.codigoMuestra ? ` · ${c.codigoMuestra}` : ''}</h3>
        <Seguimiento cita={c} />
        <div className="modal-acts"><Accion c={c} onCambio={(r) => { setC({ ...r, eventos: r.eventos || c.eventos }); onCambio?.() }} /></div>
      </>}
    </Modal>
  )
}
