import { useEffect, useState } from 'react'
import { api } from '../../api.js'
import { olvidarInfo } from '../../useAnalisis.js'
import { Icon } from '../../components/Icon.jsx'
import { useToast } from '../../components/Toast.jsx'
import { BANCOS, Marca } from '../../components/MetodoPago.jsx'

/** Yape o Plin: número, titular y QR. */
function Billetera({ tipo, nombre, datos, onCambio }) {
  const toast = useToast()
  const [numero, setNumero] = useState(datos?.numero || '')
  const [titular, setTitular] = useState(datos?.titular || '')
  const [tieneQr, setTieneQr] = useState(!!datos?.tieneQr)
  const [v, setV] = useState(0)
  const [error, setError] = useState('')
  const activo = !!datos?.numero
  const t = tipo.toLowerCase()

  const guardar = async (e) => {
    e.preventDefault(); setError('')
    try { await api(`/admin/configuracion/billetera/${t}`, { method: 'PUT', body: { numero, titular } }); olvidarInfo(); onCambio(); toast(`Datos de ${nombre} guardados`) } catch (err) { setError(err.message) }
  }
  const subirQr = async (f) => {
    if (!f) return
    if (f.size > 2 * 1024 * 1024) return toast('La imagen pesa más de 2 MB')
    const fd = new FormData(); fd.append('imagen', f)
    try { await api(`/admin/configuracion/billetera/${t}/qr`, { method: 'POST', form: fd }); setTieneQr(true); setV(Date.now()); olvidarInfo(); toast('QR actualizado') } catch (err) { toast(err.message) }
  }
  const quitar = async () => {
    try { await api(`/admin/configuracion/billetera/${t}`, { method: 'DELETE' }); setNumero(''); setTitular(''); setTieneQr(false); olvidarInfo(); onCambio(); toast(`${nombre} desactivado`) } catch (err) { toast(err.message) }
  }

  return (
    <section className="card pad aj">
      <header className="aj-h"><Marca m={tipo} grande /><div><h3>{nombre}</h3><small className={activo ? 'on' : ''}>{activo ? 'Activo · los pacientes lo ven al pagar' : 'Inactivo'}</small></div>
        {activo && <button type="button" className="btn b-ghost sm-btn" onClick={quitar}>Desactivar</button>}</header>
      <div className="aj-b">
        <form onSubmit={guardar} className="aj-f">
          {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
          <div><label className="lbl" htmlFor={`${t}N`}>Número de celular</label><input className="in" id={`${t}N`} inputMode="tel" value={numero} onChange={(e) => setNumero(e.target.value.replace(/\D/g, '').slice(0, 9))} required pattern="9[0-9]{8}" title="9 dígitos" placeholder="9XXXXXXXX" /></div>
          <div><label className="lbl" htmlFor={`${t}T`}>Titular (como aparece en {nombre})</label><input className="in" id={`${t}T`} value={titular} onChange={(e) => setTitular(e.target.value)} required maxLength={80} placeholder="Nombre y apellido" /></div>
          <button className="btn b-blue">Guardar</button>
        </form>
        <div className="aj-qr">
          {tieneQr ? <img src={`/api/info/${t}-qr?v=${v}`} alt={`QR de ${nombre} configurado`} /> : <div className="aj-qr-vacio"><Icon n="qr" /><small>Sin QR</small></div>}
          <label className="btn b-line sm-btn" htmlFor={`${t}Q`}><Icon n="upl" />{tieneQr ? 'Cambiar QR' : 'Subir QR'}</label>
          <input id={`${t}Q`} type="file" accept="image/png,image/jpeg" className="sr" onChange={(e) => subirQr(e.target.files[0])} />
          <small className="muted">En {nombre}: {tipo === 'YAPE' ? 'Mi QR → Descargar' : 'Mi QR → Compartir o guardar'}. PNG o JPG, máx. 2 MB.</small>
        </div>
      </div>
    </section>
  )
}

/** Cuenta bancaria para transferencias. */
function Cuenta({ datos, onCambio }) {
  const toast = useToast()
  const [f, setF] = useState({ banco: datos?.banco || 'BCP', titular: datos?.titular || '', cuenta: datos?.cuenta || '', cci: datos?.cci || '' })
  const [error, setError] = useState('')
  const activo = !!datos?.cuenta
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const guardar = async (e) => {
    e.preventDefault(); setError('')
    try { await api('/admin/configuracion/transferencia', { method: 'PUT', body: f }); olvidarInfo(); onCambio(); toast('Cuenta bancaria guardada') } catch (err) { setError(err.message) }
  }
  const quitar = async () => {
    try { await api('/admin/configuracion/transferencia', { method: 'DELETE' }); setF({ banco: 'BCP', titular: '', cuenta: '', cci: '' }); olvidarInfo(); onCambio(); toast('Transferencias desactivadas') } catch (err) { toast(err.message) }
  }
  return (
    <section className="card pad aj">
      <header className="aj-h"><Marca m="TRANSFERENCIA" grande /><div><h3>Transferencia bancaria</h3><small className={activo ? 'on' : ''}>{activo ? 'Activo · los pacientes lo ven al pagar' : 'Inactivo'}</small></div>
        {activo && <button type="button" className="btn b-ghost sm-btn" onClick={quitar}>Desactivar</button>}</header>
      <form onSubmit={guardar} className="aj-f aj-g">
        {error && <div className="err" style={{ display: 'block', gridColumn: '1/-1' }} role="alert">{error}</div>}
        <div><label className="lbl" htmlFor="tB">Banco</label><select className="in" id="tB" value={f.banco} onChange={set('banco')}>{BANCOS.filter((b) => b !== 'Otro').map((b) => <option key={b}>{b}</option>)}</select></div>
        <div><label className="lbl" htmlFor="tT">Titular de la cuenta</label><input className="in" id="tT" value={f.titular} onChange={set('titular')} required maxLength={80} placeholder="Nombre o razón social" /></div>
        <div><label className="lbl" htmlFor="tC">Número de cuenta</label><input className="in" id="tC" inputMode="numeric" data-solo="0-9-" data-aviso="Solo números y guiones" value={f.cuenta} onChange={(e) => setF({ ...f, cuenta: e.target.value.replace(/[^0-9-]/g, '').slice(0, 24) })} required placeholder="Ej. 191-12345678-0-12" /></div>
        <div><label className="lbl" htmlFor="tI">CCI (20 dígitos)</label><input className="in" id="tI" inputMode="numeric" value={f.cci} onChange={(e) => setF({ ...f, cci: e.target.value.replace(/\D/g, '').slice(0, 20) })} required pattern="[0-9]{20}" title="20 dígitos" placeholder="00219100123456780120" /></div>
        <div style={{ gridColumn: '1/-1' }}><button className="btn b-blue">Guardar</button></div>
      </form>
    </section>
  )
}

/** Medios de pago en línea que verá el paciente: Yape, Plin y transferencia. */
export default function Ajustes() {
  const [d, setD] = useState(null)
  const [error, setError] = useState('')
  const cargar = () => api('/admin/configuracion/pagos').then(setD).catch((e) => setError(e.message))
  useEffect(() => { cargar() }, [])
  return (
    <>
      <div className="mh"><div><h1 className="h2">Ajustes de pago</h1><p>Activa los medios con los que los pacientes pueden pagar en línea. El pago en la sede siempre está disponible.</p></div></div>
      {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
      {!d && !error && <p className="loading">Cargando…</p>}
      {d && <div className="aj-lista">
        <Billetera tipo="YAPE" nombre="Yape" datos={d.yape} onCambio={cargar} />
        <Billetera tipo="PLIN" nombre="Plin" datos={d.plin} onCambio={cargar} />
        <Cuenta datos={d.transferencia} onCambio={cargar} />
        <p className="note">El paciente ve estos datos con el monto exacto, paga y registra el número de operación. El personal lo confirma en «Pagos».</p>
      </div>}
    </>
  )
}
