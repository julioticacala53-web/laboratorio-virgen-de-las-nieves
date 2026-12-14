import { useCallback, useEffect, useState } from 'react'
import { api, fechaHora, hace, soles } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Modal from '../../components/Modal.jsx'
import { useToast } from '../../components/Toast.jsx'
import { METODOS, Marca } from '../../components/MetodoPago.jsx'

/** Confirmación de pagos en línea (Yape, Plin y transferencias) contra las notificaciones y el estado de cuenta del laboratorio. */
export default function Pagos() {
  const toast = useToast()
  const [lista, setLista] = useState(null)
  const [error, setError] = useState('')
  const [foto, setFoto] = useState(null)
  const [rechazo, setRechazo] = useState(null)
  const [motivo, setMotivo] = useState('')
  const cargar = useCallback(() => api('/personal/pagos').then(setLista).catch((e) => setError(e.message)), [])
  useEffect(() => { cargar() }, [cargar])
  const revisar = async (c, aprobar) => {
    try { await api(`/personal/pagos/${c.id}/revision`, { method: 'POST', body: { aprobar, motivo: aprobar ? null : motivo } }); toast(aprobar ? 'Pago confirmado. Se avisó al paciente.' : 'Pago observado. Se avisó al paciente.'); setRechazo(null); setMotivo(''); cargar() }
    catch (e) { toast(e.message) }
  }
  return (
    <>
      <div className="mh"><div><h1 className="h2">Pagos en línea</h1><p>Compara cada número de operación con las notificaciones de Yape o Plin, o con el estado de cuenta del banco, antes de confirmar.</p></div></div>
      {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
      {!lista && <p className="loading">Cargando…</p>}
      {lista?.length === 0 && <div className="card empty"><Icon n="check" style={{ width: 36, height: 36, color: 'var(--ok)' }} /><p style={{ marginTop: 8 }}>No hay pagos por revisar.</p></div>}
      <div className="pagos">
        {lista?.map((c) => (
          <div key={c.id} className="card pago">
            <div className="pago-h"><Marca m={c.pago.metodo} /><span className="xs muted">{METODOS[c.pago.metodo]?.corto}</span><b>{soles(c.pago.monto)}</b><small>{hace(c.pago.reportadoEn)}</small></div>
            <dl>
              <div><dt>Operación</dt><dd className="mono big">{c.pago.operacion}</dd></div>
              {c.pago.bancoOrigen && <div><dt>Banco de origen</dt><dd>{c.pago.bancoOrigen}</dd></div>}
              <div><dt>Celular</dt><dd>{c.pago.celularPagador || '—'}</dd></div>
              <div><dt>Paciente</dt><dd>{c.paciente}<small>DNI {c.dniPaciente}</small></dd></div>
              <div><dt>Orden</dt><dd>{c.codigo}<small>Cita {fechaHora(c.fechaHora)}</small></dd></div>
            </dl>
            {c.pago.tieneComprobante ? <button className="btn b-ghost sm-btn" onClick={() => setFoto(c)}><Icon n="eye" />Ver captura</button> : <p className="muted xs">Sin captura adjunta</p>}
            <div className="pago-f"><button className="btn b-line" onClick={() => setRechazo(c)}>Observar</button><button className="btn b-blue" onClick={() => revisar(c, true)}><Icon n="check" />Confirmar</button></div>
          </div>))}
      </div>
      {foto && <Modal titulo={`Captura · op. ${foto.pago.operacion}`} onClose={() => setFoto(null)}><img src={`/api/personal/pagos/${foto.id}/comprobante`} alt="Captura del comprobante de pago" style={{ width: '100%', borderRadius: 12 }} /></Modal>}
      {rechazo && <Modal titulo="Observar pago" onClose={() => setRechazo(null)}>
        <p className="sm muted">El paciente recibirá un correo con el motivo y podrá registrar otra operación.</p>
        <label className="lbl" htmlFor="mr" style={{ marginTop: 12 }}>Motivo</label>
        <input className="in" id="mr" value={motivo} onChange={(e) => setMotivo(e.target.value)} maxLength={200} placeholder="Ej. No encontramos la operación o el monto no coincide" />
        <div className="modal-acts"><button className="btn b-red" disabled={!motivo.trim()} onClick={() => revisar(rechazo, false)}>Observar pago</button></div></Modal>}
    </>
  )
}
