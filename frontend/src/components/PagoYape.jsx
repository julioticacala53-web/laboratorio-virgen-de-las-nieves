import { useState } from 'react'
import { useAuth } from '../auth.jsx'
import { api, soles } from '../api.js'
import { useInfo } from '../useAnalisis.js'
import { Icon } from './Icon.jsx'
import Modal from './Modal.jsx'

/**
 * Pago con Yape: se muestra el número/QR del laboratorio y el monto exacto; el paciente
 * registra el número de operación y el personal lo confirma.
 */
export default function PagoYape({ cita, onClose, onPagado }) {
  const { perfil } = useAuth()
  const info = useInfo()
  const [op, setOp] = useState('')
  const [cel, setCel] = useState(perfil?.celular || '')
  const [img, setImg] = useState(null)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [copiado, setCopiado] = useState(false)
  const pago = cita.pago

  const enviar = async (e) => {
    e.preventDefault(); setError('')
    if (img && img.size > 2 * 1024 * 1024) return setError('La captura pesa más de 2 MB')
    setEnviando(true)
    const fd = new FormData()
    fd.append('operacion', op.trim()); fd.append('celular', cel.trim())
    if (img) fd.append('captura', img)
    try { const c = await api(`/paciente/pagos/${cita.id}`, { method: 'POST', form: fd }); onPagado(c) }
    catch (err) { setError(err.message) } finally { setEnviando(false) }
  }
  const copiar = async () => { try { await navigator.clipboard.writeText(info.yapeNumero); setCopiado(true); setTimeout(() => setCopiado(false), 1800) } catch { /* sin portapapeles */ } }

  return (
    <Modal titulo={`Pagar con Yape · ${cita.codigo}`} onClose={onClose} ancho={620}>
      {!info && <p className="loading">Cargando…</p>}
      {info && !info.yapeNumero && <div className="warn-msg">El pago con Yape no está disponible en este momento. Puedes pagar en la sede antes de la toma de muestra.</div>}
      {info?.yapeNumero && (
        <div className="yape">
          <div className="yape-card">
            <div className="yape-top"><span className="yape-logo">yape</span><span>Monto exacto</span></div>
            <div className="yape-monto">{soles(pago.monto)}</div>
            {info.yapeQr ? <img src="/api/info/yape-qr" alt="Código QR de Yape del laboratorio" className="yape-qr" /> : <div className="yape-qr vacio"><Icon n="qr" /><small>Yapea al número</small></div>}
            <div className="yape-num"><b>{info.yapeNumero.replace(/(\d{3})(\d{3})(\d{3})/, '$1 $2 $3')}</b>
              <button type="button" onClick={copiar} className="chip">{copiado ? '¡Copiado!' : 'Copiar'}</button></div>
            {info.yapeTitular && <small>A nombre de <b>{info.yapeTitular}</b></small>}
          </div>
          <form onSubmit={enviar} className="yape-form">
            <ol className="pasos">
              <li>Abre Yape y escanea el QR o yapea al número.</li>
              <li>Envía exactamente <b>{soles(pago.monto)}</b>. En el mensaje escribe <b>{cita.codigo}</b>.</li>
              <li>Copia el <b>número de operación</b> del comprobante y regístralo aquí.</li>
            </ol>
            {pago.estado === 'RECHAZADO' && <div className="err" style={{ display: 'block' }}>Tu pago anterior fue observado: {pago.motivoRechazo}</div>}
            {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
            <div><label className="lbl" htmlFor="yOp">Número de operación</label>
              <input className="in" id="yOp" inputMode="numeric" value={op} onChange={(e) => setOp(e.target.value.replace(/\D/g, '').slice(0, 12))} required pattern="[0-9]{6,12}" title="Entre 6 y 12 dígitos" placeholder="Ej. 01234567" /></div>
            <div><label className="lbl" htmlFor="yCel">Celular desde el que yapeaste</label>
              <input className="in" id="yCel" inputMode="tel" value={cel} onChange={(e) => setCel(e.target.value.replace(/\D/g, '').slice(0, 9))} required pattern="9[0-9]{8}" title="9 dígitos" /></div>
            <div><label className="lbl" htmlFor="yImg">Captura del Yape <span className="muted">(opcional)</span></label>
              <label className="up sm" htmlFor="yImg"><Icon n="upl" /> {img ? img.name : 'Elegir imagen JPG o PNG (máx. 2 MB)'}</label>
              <input id="yImg" type="file" accept="image/png,image/jpeg" className="sr" onChange={(e) => setImg(e.target.files[0] || null)} /></div>
            <button className="btn b-red" disabled={enviando}>{enviando ? 'Enviando…' : 'Registrar mi pago'}</button>
            <p className="note">El personal verifica el Yape y te confirma por correo. Nunca te pediremos tu clave de Yape.</p>
          </form>
        </div>
      )}
    </Modal>
  )
}
