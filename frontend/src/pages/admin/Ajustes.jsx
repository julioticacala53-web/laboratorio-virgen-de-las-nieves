import { useEffect, useState } from 'react'
import { api } from '../../api.js'
import { olvidarInfo } from '../../useAnalisis.js'
import { Icon } from '../../components/Icon.jsx'
import { useToast } from '../../components/Toast.jsx'

/** Datos de cobro con Yape que verá el paciente. */
export default function Ajustes() {
  const toast = useToast()
  const [numero, setNumero] = useState('')
  const [titular, setTitular] = useState('')
  const [tieneQr, setTieneQr] = useState(false)
  const [v, setV] = useState(0)
  const [error, setError] = useState('')
  const [listo, setListo] = useState(false)
  useEffect(() => { api('/admin/configuracion/yape').then((y) => { setNumero(y.numero || ''); setTitular(y.titular || ''); setTieneQr(y.tieneQr) }).catch(() => {}).finally(() => setListo(true)) }, [])
  const guardar = async (e) => {
    e.preventDefault(); setError('')
    try { await api('/admin/configuracion/yape', { method: 'PUT', body: { numero, titular } }); olvidarInfo(); toast('Datos de Yape guardados') } catch (err) { setError(err.message) }
  }
  const subirQr = async (f) => {
    if (!f) return
    if (f.size > 2 * 1024 * 1024) return toast('La imagen pesa más de 2 MB')
    const fd = new FormData(); fd.append('imagen', f)
    try { await api('/admin/configuracion/yape-qr', { method: 'POST', form: fd }); setTieneQr(true); setV(Date.now()); olvidarInfo(); toast('QR actualizado') } catch (err) { toast(err.message) }
  }
  return (
    <>
      <div className="mh"><div><h1 className="h2">Ajustes de pago</h1><p>Configura el Yape donde los pacientes pagarán sus análisis.</p></div></div>
      {!listo ? <p className="loading">Cargando…</p> : <div className="g2">
        <form className="card pad" onSubmit={guardar} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <h3><span className="yape-mini">yape</span> Datos de cobro</h3>
          {error && <div className="err" style={{ display: 'block' }} role="alert">{error}</div>}
          <div><label className="lbl" htmlFor="yN">Número de celular con Yape</label><input className="in" id="yN" inputMode="tel" value={numero} onChange={(e) => setNumero(e.target.value.replace(/\D/g, '').slice(0, 9))} required pattern="9[0-9]{8}" title="9 dígitos" placeholder="9XXXXXXXX" /></div>
          <div><label className="lbl" htmlFor="yT">Nombre del titular (como aparece en Yape)</label><input className="in" id="yT" value={titular} onChange={(e) => setTitular(e.target.value)} required maxLength={80} placeholder="Ej. Julio T." /></div>
          <button className="btn b-blue">Guardar</button>
          <p className="note">El paciente verá este número y el monto exacto. Registra el número de operación y el personal confirma el pago en «Pagos».</p>
        </form>
        <div className="card pad" style={{ textAlign: 'center' }}>
          <h3 style={{ marginBottom: 12 }}>Código QR</h3>
          {tieneQr ? <img src={`/api/info/yape-qr?v=${v}`} alt="QR de Yape configurado" style={{ width: 220, height: 220, objectFit: 'contain', borderRadius: 14, border: '1px solid var(--line)' }} /> : <div className="yape-qr vacio" style={{ margin: '0 auto' }}><Icon n="qr" /><small>Sin QR</small></div>}
          <label className="btn b-line" style={{ marginTop: 16 }} htmlFor="qrf"><Icon n="upl" />{tieneQr ? 'Cambiar QR' : 'Subir QR'}</label>
          <input id="qrf" type="file" accept="image/png,image/jpeg" className="sr" onChange={(e) => subirQr(e.target.files[0])} />
          <p className="note">En la app Yape: <b>Mi QR → Descargar</b>. Sube esa imagen (PNG o JPG, máx. 2 MB).</p>
        </div>
      </div>}
    </>
  )
}
