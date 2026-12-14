import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import { Icon } from '../components/Icon.jsx'
import { ESTADOS, PAGOS, api, diaCorto, fecha, hora, soles } from '../api.js'
import Evolucion from '../components/Evolucion.jsx'
import Modal from '../components/Modal.jsx'
import PagoEnLinea from '../components/PagoEnLinea.jsx'
import { enLineaDisponibles, etiquetaPago } from '../components/MetodoPago.jsx'
import { useInfo } from '../useAnalisis.js'
import Seguimiento from '../components/Seguimiento.jsx'
import { useToast } from '../components/Toast.jsx'
import Topo from '../components/Topo.jsx'

export default function Paciente() {
  const { perfil } = useAuth()
  const [citas, setCitas] = useState(null)
  const [error, setError] = useState('')
  const [series, setSeries] = useState(null)
  const [confirmar, setConfirmar] = useState(null)
  const [pagar, setPagar] = useState(null)
  const [detalle, setDetalle] = useState(null)
  const toast = useToast()
  const cargar = useCallback(() => api('/paciente/citas').then(setCitas).catch((e) => setError(e.message)), [])
  useEffect(() => { cargar(); api('/paciente/evolucion').then(setSeries).catch(() => setSeries([])) }, [cargar])

  const cancelar = async (c) => {
    try { await api(`/paciente/citas/${c.id}/cancelar`, { method: 'PATCH' }); toast('Cita cancelada'); setConfirmar(null); setDetalle(null); cargar() }
    catch (e) { toast(e.message) }
  }
  const verDetalle = async (c) => { try { setDetalle(await api(`/paciente/citas/${c.id}`)) } catch (e) { toast(e.message) } }

  const info = useInfo()
  const enLinea = info ? enLineaDisponibles(info).length > 0 : false
  const ahora = new Date()
  const activas = (citas || []).filter((c) => !['PUBLICADA', 'CANCELADA'].includes(c.estado))
  const proxima = (citas || []).filter((c) => new Date(c.fechaHora) > ahora && c.estado === 'PENDIENTE').sort((a, b) => a.fechaHora.localeCompare(b.fechaHora))[0]
  const listos = (citas || []).filter((c) => c.estado === 'PUBLICADA').length
  const nombres = (c) => c.analisis.map((a) => a.nombre).join(', ')
  const ayuno = (c) => { const h = Math.max(0, ...c.analisis.map((a) => a.ayunoHoras)); return h ? `Ven con ${h} horas de ayuno` : 'No requiere ayuno' }
  const dc = proxima && diaCorto(new Date(proxima.fechaHora))
  const puedePagar = (c) => enLinea && ['PENDIENTE', 'RECHAZADO'].includes(c.pago?.estado) && ['PENDIENTE'].includes(c.estado)

  return (
    <>
      <div className="mh"><div><h1 className="h2">Hola, <em className="s">{perfil.nombres.split(' ')[0]}</em></h1><p>{listos ? `Tienes ${listos} resultado${listos > 1 ? 's' : ''} listo${listos > 1 ? 's' : ''}.` : 'Aquí verás tus citas, pagos y resultados.'}</p></div>
        <Link className="btn b-red" to="/paciente/reservar"><Icon n="cal" />Nueva cita</Link></div>
      {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
      <div className="g2">
        {proxima ? (
          <div className="card next"><div className="date"><small>{dc.mes}</small><b>{String(dc.num).padStart(2, '0')}</b><small>{dc.dia}</small></div>
            <div style={{ flex: 1 }}><span className="tag">Próxima cita · {proxima.codigo}</span><h3 style={{ margin: '10px 0 6px' }}>{nombres(proxima)}</h3>
              <p className="muted sm">{hora(proxima.fechaHora)} · {proxima.modalidad === 'SEDE' ? 'Sede principal' : `A domicilio: ${proxima.direccion}`}</p>
              <p className="sm" style={{ color: 'var(--warn)', fontWeight: 600, marginTop: 4 }}>{ayuno(proxima)}{proxima.tieneOrden ? ' · lleva tu orden médica' : ''}</p>
              <div className="row-acts">
                <span className={`st ${PAGOS[proxima.pago.estado][1]}`}>{PAGOS[proxima.pago.estado][0]}{proxima.pago.metodo === 'SEDE' && proxima.pago.estado === 'PENDIENTE' ? ' · en sede' : ''}</span>
                {puedePagar(proxima) && <button className="btn b-red sm-btn" onClick={() => setPagar(proxima)}><Icon n="wallet" />Pagar en línea</button>}
                {confirmar === proxima.id
                  ? <span className="confirm-in">¿Cancelar? <button className="btn b-red sm-btn" onClick={() => cancelar(proxima)}>Sí</button><button className="btn b-line sm-btn" onClick={() => setConfirmar(null)}>No</button></span>
                  : <button className="btn b-line sm-btn" onClick={() => setConfirmar(proxima.id)}>Cancelar cita</button>}
              </div></div></div>
        ) : (
          <div className="card next"><div className="ico b"><Icon n="cal" /></div><div><h3>Sin citas próximas</h3><p className="muted sm">Reserva cuando lo necesites.</p></div></div>
        )}
        <div className="card ready"><Topo semilla={4} lineas={10} /><p>Resultados listos</p><div className="big">{citas ? listos : '–'}</div><p>{activas.length ? `${activas.length} orden${activas.length > 1 ? 'es' : ''} en curso` : 'Listos para ver y descargar en PDF'}</p><img src="/img/tubos.jpg" alt="" /></div>
      </div>
      {series?.length > 0 && <div style={{ marginBottom: 18 }}><Evolucion series={series} /></div>}
      <div className="card tcard"><div className="th2"><h3>Mis citas y resultados</h3><span className="muted sm">Toca una orden para ver su seguimiento</span></div>
        <div className="tscroll"><table><thead><tr><th className="hide-s">Orden</th><th>Análisis</th><th className="hide-s">Fecha</th><th>Estado</th><th className="hide-s">Pago</th><th /></tr></thead>
          <tbody>
            {!citas && !error && <tr><td colSpan={6} className="loading">Cargando…</td></tr>}
            {citas?.length === 0 && <tr><td colSpan={6} className="loading">Todavía no tienes citas. <Link to="/paciente/reservar" className="lnk">Reserva la primera</Link>.</td></tr>}
            {citas?.map((c) => { const [t, cls] = ESTADOS[c.estado]; return (
              <tr key={c.id} className="clic" onClick={() => verDetalle(c)}>
                <td className="hide-s"><b style={{ whiteSpace: 'nowrap' }}>{c.codigo}</b></td>
                <td>{nombres(c)}<div className="muted sm show-s">{c.codigo} · {fecha(c.fechaHora)}</div></td><td className="hide-s">{fecha(c.fechaHora)}</td>
                <td><span className={`st ${cls}`}>{t}</span></td>
                <td className="hide-s">{c.estado !== 'CANCELADA' && <span className={`st ${PAGOS[c.pago.estado][1]}`}>{PAGOS[c.pago.estado][0]}</span>}</td>
                <td className="num" onClick={(e) => e.stopPropagation()}>
                  {c.estado === 'PUBLICADA' && <Link className="btn b-ghost sm-btn" to={`/resultados/${c.id}`}><span className="hide-s">Ver resultado</span><span className="show-s">Ver</span></Link>}
                  {puedePagar(c) && <button className="btn b-ghost sm-btn" onClick={() => setPagar(c)}>Pagar</button>}
                </td></tr>) })}
          </tbody></table></div></div>

      {pagar && <PagoEnLinea cita={pagar} onClose={() => setPagar(null)} onPagado={() => { setPagar(null); toast('Pago registrado. Te avisaremos cuando lo confirmemos.'); cargar() }} />}
      {detalle && (
        <Modal titulo={`Orden ${detalle.codigo}`} onClose={() => setDetalle(null)}>
          <p className="muted sm" style={{ marginBottom: 14 }}>{nombres(detalle)} · {fecha(detalle.fechaHora)} {hora(detalle.fechaHora)} · {detalle.modalidad === 'SEDE' ? 'Sede' : 'Domicilio'} · {soles(detalle.total)}
            {detalle.codigoMuestra && <> · Muestra <b>{detalle.codigoMuestra}</b></>}</p>
          <Seguimiento cita={detalle} detalle={false} />
          <div className="pay-line"><span>Pago:</span> <span className={`st ${PAGOS[detalle.pago.estado][1]}`}>{PAGOS[detalle.pago.estado][0]}</span>
            <span className="muted sm">{etiquetaPago(detalle.pago)}</span></div>
          {detalle.pago.estado === 'RECHAZADO' && <p className="err" style={{ display: 'block', marginTop: 10 }}>Observación: {detalle.pago.motivoRechazo}</p>}
          <div className="modal-acts">
            {detalle.estado === 'PUBLICADA' && <Link className="btn b-blue" to={`/resultados/${detalle.id}`}>Ver resultado</Link>}
            {puedePagar(detalle) && <button className="btn b-red" onClick={() => { setPagar(detalle); setDetalle(null) }}>Pagar en línea</button>}
            {detalle.estado === 'PENDIENTE' && (confirmar === 'm' + detalle.id
              ? <><span className="sm">¿Seguro?</span><button className="btn b-red" onClick={() => cancelar(detalle)}>Sí, cancelar</button><button className="btn b-line" onClick={() => setConfirmar(null)}>No</button></>
              : <button className="btn b-line" onClick={() => setConfirmar('m' + detalle.id)}>Cancelar cita</button>)}
          </div>
        </Modal>
      )}
    </>
  )
}
