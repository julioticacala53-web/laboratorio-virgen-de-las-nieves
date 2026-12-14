import { useState } from 'react'
import { useAuth } from '../auth.jsx'
import { api, soles } from '../api.js'
import { useInfo } from '../useAnalisis.js'
import { Icon } from './Icon.jsx'
import Modal from './Modal.jsx'
import { BANCOS, EN_LINEA, METODOS, Marca, enLineaDisponibles } from './MetodoPago.jsx'

const sep = (n) => (n || '').replace(/(\d{3})(\d{3})(\d{3})/, '$1 $2 $3')

/** Dato con botón para copiarlo al portapapeles. */
function Copiable({ etiqueta, valor, mostrar }) {
  const [ok, setOk] = useState(false)
  const copiar = async () => { try { await navigator.clipboard.writeText(valor); setOk(true); setTimeout(() => setOk(false), 1600) } catch { /* sin portapapeles */ } }
  return (
    <div className="cp">
      <small>{etiqueta}</small>
      <div><b>{mostrar || valor}</b><button type="button" className="cp-btn" onClick={copiar} aria-label={`Copiar ${etiqueta}`}>{ok ? <><Icon n="check" />Copiado</> : 'Copiar'}</button></div>
    </div>
  )
}

/**
 * Pago en línea de una cita: el paciente elige Yape, Plin o transferencia, ve los datos del laboratorio
 * (QR, número o cuenta) con el monto exacto y registra el número de operación para que el personal lo confirme.
 */
export default function PagoEnLinea({ cita, onClose, onPagado }) {
  const { perfil } = useAuth()
  const info = useInfo()
  const pago = cita.pago
  const opciones = info ? enLineaDisponibles(info) : []
  const [elegido, setElegido] = useState(null)
  const m = elegido && opciones.includes(elegido) ? elegido : (opciones.includes(pago.metodo) ? pago.metodo : opciones[0])
  const [op, setOp] = useState('')
  const [cel, setCel] = useState(perfil?.celular || '')
  const [banco, setBanco] = useState('')
  const [img, setImg] = useState(null)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)
  const esBilletera = m === 'YAPE' || m === 'PLIN'
  const app = METODOS[m]?.nombre
  const tr = info?.transferencia

  const enviar = async (e) => {
    e.preventDefault(); setError('')
    if (img && img.size > 2 * 1024 * 1024) return setError('La captura pesa más de 2 MB')
    setEnviando(true)
    const fd = new FormData()
    fd.append('metodo', m); fd.append('operacion', op.trim())
    if (cel.trim()) fd.append('celular', cel.trim())
    if (m === 'TRANSFERENCIA') fd.append('banco', banco)
    if (img) fd.append('captura', img)
    try { const c = await api(`/paciente/pagos/${cita.id}`, { method: 'POST', form: fd }); onPagado(c) }
    catch (err) { setError(err.message) } finally { setEnviando(false) }
  }

  return (
    <Modal titulo={`Pagar la cita ${cita.codigo}`} onClose={onClose} ancho={780}>
      {!info && <p className="loading">Cargando…</p>}
      {info && !opciones.length && <div className="warn-msg">El pago en línea no está disponible en este momento. Puedes pagar en la sede antes de la toma de muestra.</div>}
      {m && <>
        <div className="paytabs" role="tablist" aria-label="Método de pago">
          {EN_LINEA.filter((x) => opciones.includes(x)).map((x) => (
            <button key={x} type="button" role="tab" aria-selected={x === m} className={`paytab ${x === m ? 'on' : ''}`} onClick={() => { setElegido(x); setError('') }}>
              <Marca m={x} /><span>{METODOS[x].corto}</span>
            </button>))}
        </div>

        <div className="pay">
          <div className={`pay-card pc-${m.toLowerCase()}`}>
            <div className="pay-monto"><small>Monto exacto</small><b>{soles(pago.monto)}</b><span>Cita {cita.codigo}</span></div>
            {esBilletera && (info[`${m.toLowerCase()}Qr`]
              ? <figure className="pay-qr"><img src={`/api/info/${m.toLowerCase()}-qr`} alt={`Código QR de ${app} del laboratorio`} /><figcaption>Escanéalo desde {app}</figcaption></figure>
              : null)}
            {esBilletera && <div className="pay-datos">
              <Copiable etiqueta={`Número ${app}`} valor={info[`${m.toLowerCase()}Numero`]} mostrar={sep(info[`${m.toLowerCase()}Numero`])} />
              {info[`${m.toLowerCase()}Titular`] && <div className="cp"><small>Titular</small><div><b className="t">{info[`${m.toLowerCase()}Titular`]}</b></div></div>}
            </div>}
            {m === 'TRANSFERENCIA' && <div className="pay-datos">
              <div className="pay-banco"><Marca m="TRANSFERENCIA" grande /><div><b>{tr.banco}</b><small>{tr.titular}</small></div></div>
              <Copiable etiqueta="Cuenta" valor={tr.cuenta.replace(/-/g, '')} mostrar={tr.cuenta} />
              {tr.cci && <Copiable etiqueta="CCI (desde otro banco)" valor={tr.cci} mostrar={tr.cci.replace(/(\d{3})(\d{3})(\d{12})(\d{2})/, '$1-$2-$3-$4')} />}
            </div>}
          </div>

          <form onSubmit={enviar} className="pay-form">
            <ol className="pasos">
              {esBilletera && <li>Abre {app} y {info[`${m.toLowerCase()}Qr`] ? 'escanea el QR o paga' : 'paga'} al número <b>{sep(info[`${m.toLowerCase()}Numero`])}</b>.</li>}
              {m === 'TRANSFERENCIA' && <li>Transfiere desde tu banco a la cuenta {tr.banco}. Si tu banco es otro, usa el CCI.</li>}
              <li>Envía exactamente <b>{soles(pago.monto)}</b>. En el mensaje o concepto escribe <b>{cita.codigo}</b>.</li>
              <li>Copia el <b>número de operación</b> del comprobante y regístralo aquí.</li>
            </ol>
            {pago.estado === 'RECHAZADO' && <div className="err" style={{ display: 'block' }}>Tu pago anterior fue observado: {pago.motivoRechazo}</div>}
            {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
            <div><label className="lbl" htmlFor="pOp">Número de operación</label>
              <input className="in" id="pOp" inputMode={esBilletera ? 'numeric' : 'text'} value={op} required
                onChange={(e) => setOp(esBilletera ? e.target.value.replace(/\D/g, '').slice(0, 12) : e.target.value.replace(/[^0-9A-Za-z-]/g, '').slice(0, 20))}
                pattern={esBilletera ? '[0-9]{6,12}' : '[0-9A-Za-z-]{4,20}'} title={esBilletera ? 'Entre 6 y 12 dígitos' : 'Entre 4 y 20 caracteres'} placeholder={esBilletera ? 'Ej. 01234567' : 'Ej. 123456789'} /></div>
            {m === 'TRANSFERENCIA' && <div><label className="lbl" htmlFor="pBan">¿Desde qué banco transferiste?</label>
              <select className="in" id="pBan" value={banco} onChange={(e) => setBanco(e.target.value)} required>
                <option value="">Elige tu banco</option>{BANCOS.map((b) => <option key={b}>{b}</option>)}</select></div>}
            <div><label className="lbl" htmlFor="pCel">Celular desde el que pagaste {!esBilletera && <span className="muted">(opcional)</span>}</label>
              <input className="in" id="pCel" inputMode="tel" value={cel} onChange={(e) => setCel(e.target.value.replace(/\D/g, '').slice(0, 9))} required={esBilletera} pattern="9[0-9]{8}" title="9 dígitos" /></div>
            <div><label className="lbl" htmlFor="pImg">Captura del comprobante <span className="muted">(opcional)</span></label>
              <label className="up sm" htmlFor="pImg"><Icon n="upl" /> {img ? img.name : 'Elegir imagen JPG o PNG (máx. 2 MB)'}</label>
              <input id="pImg" type="file" accept="image/png,image/jpeg" className="sr" onChange={(e) => setImg(e.target.files[0] || null)} /></div>
            <button className="btn b-red" disabled={enviando}>{enviando ? 'Enviando…' : 'Registrar mi pago'}</button>
            <p className="note"><Icon n="shield" style={{ width: 15, height: 15, verticalAlign: -3 }} /> El personal verifica el pago y te confirma por correo. Nunca te pediremos claves ni códigos de tu banco o billetera.</p>
          </form>
        </div>
      </>}
    </Modal>
  )
}
