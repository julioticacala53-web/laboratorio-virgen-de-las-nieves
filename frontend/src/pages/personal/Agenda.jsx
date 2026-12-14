import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../../auth.jsx'
import { ESTADOS, PAGOS, api, hora, isoLocal, soles } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import { Accion, FichaCita } from './CitaStaff.jsx'
import { METODOS } from '../../components/MetodoPago.jsx'

export default function Agenda() {
  const { perfil } = useAuth()
  const [dia, setDia] = useState(isoLocal(new Date()))
  const [citas, setCitas] = useState(null)
  const [res, setRes] = useState(null)
  const [error, setError] = useState('')
  const [ficha, setFicha] = useState(null)
  const [filtro, setFiltro] = useState('')
  const cargar = useCallback(() => {
    api('/personal/resumen').then(setRes).catch(() => {})
    return api(`/personal/citas?fecha=${dia}`).then(setCitas).catch((e) => setError(e.message))
  }, [dia])
  useEffect(() => { setCitas(null); cargar() }, [cargar])
  const mover = (n) => { const d = new Date(dia + 'T12:00'); d.setDate(d.getDate() + n); setDia(isoLocal(d)) }
  const filas = (citas || []).filter((c) => !filtro || c.estado === filtro)
  const max = res ? Math.max(...res.semana.map((x) => x.citas), 1) : 1

  return (
    <>
      <div className="mh"><div><h1 className="h2">Agenda del laboratorio</h1><p>Hola, {perfil.nombres.split(' ')[0]}. Recibe muestras, sigue su estado y asigna médicos.</p></div>
        <div className="dnav"><button className="btn b-line sm-btn" onClick={() => mover(-1)} aria-label="Día anterior">‹</button>
          <input type="date" className="in" value={dia} onChange={(e) => e.target.value && setDia(e.target.value)} aria-label="Fecha" />
          <button className="btn b-line sm-btn" onClick={() => mover(1)} aria-label="Día siguiente">›</button>
          {dia !== isoLocal(new Date()) && <button className="btn b-ghost sm-btn" onClick={() => setDia(isoLocal(new Date()))}>Hoy</button>}</div></div>
      {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
      {res && (
        <div className="kpis">
          <div className="card kpi"><small>Citas de hoy</small><b>{res.citasHoy}</b><span>{res.domicilio} a domicilio</span></div>
          <div className="card kpi"><small>Por recibir</small><b>{res.porRecibir}</b><span>pacientes por atender</span></div>
          <div className="card kpi"><small>En laboratorio</small><b>{res.enLaboratorio}</b><span>{res.porValidar} por validar</span></div>
          <div className="card kpi"><small>Cobrado hoy</small><b>{soles(res.ingresosHoy)}</b><span>{res.pagosPorConfirmar} pago{res.pagosPorConfirmar === 1 ? '' : 's'} por revisar</span></div>
          <div className="card kpi week"><small>Citas por día · últimos 7 días</small>
            <div className="bars">{res.semana.map((d, i) => { const f = new Date(d.fecha + 'T12:00'); return (
              <div key={d.fecha} className={`bar ${i === 6 ? 'hoy' : ''}`} title={`${d.citas} citas`}><em>{d.citas}</em><i style={{ height: `${Math.max(4, (d.citas / max) * 100)}%` }} /><span>{['D', 'L', 'M', 'M', 'J', 'V', 'S'][f.getDay()]}</span></div>) })}</div></div>
        </div>
      )}
      <div className="card tcard"><div className="th2"><h3>{new Date(dia + 'T12:00').toLocaleDateString('es-PE', { weekday: 'long', day: 'numeric', month: 'long' })}</h3>
        <div className="seg-w">{[['', 'Todas'], ['PENDIENTE', 'Por recibir'], ['EN_ANALISIS', 'En análisis'], ['EN_VALIDACION', 'Por validar'], ['PUBLICADA', 'Listas']].map(([k, t]) => <button key={k} className={`chip ${filtro === k ? 'on' : ''}`} onClick={() => setFiltro(k)}>{t}</button>)}</div></div>
        <div className="tscroll"><table><thead><tr><th>Hora</th><th>Paciente</th><th className="hide-s">Análisis</th><th>Estado</th><th className="hide-s">Pago</th><th /></tr></thead>
          <tbody>
            {!citas && <tr><td colSpan={6} className="loading">Cargando…</td></tr>}
            {citas && !filas.length && <tr><td colSpan={6} className="loading">No hay citas{filtro ? ' con ese filtro' : ' para esta fecha'}.</td></tr>}
            {filas.map((c) => (
              <tr key={c.id} className="clic" onClick={() => setFicha(c.id)}>
                <td><b style={{ whiteSpace: 'nowrap' }}>{hora(c.fechaHora)}</b>{c.modalidad === 'DOMICILIO' && <div className="muted xs"><Icon n="van" style={{ width: 14, height: 14, verticalAlign: -2 }} /> Domicilio</div>}</td>
                <td><b>{c.paciente}</b><div className="muted sm">{c.codigo}{c.medico ? ` · ${c.medico}` : ''}</div></td>
                <td className="hide-s muted sm">{c.analisis.map((a) => a.nombre).join(', ')}</td>
                <td><span className={`st ${ESTADOS[c.estado][1]}`}>{ESTADOS[c.estado][0]}</span></td>
                <td className="hide-s">{c.estado !== 'CANCELADA' && <span className={`st ${PAGOS[c.pago.estado][1]}`}>{c.pago.metodo !== 'SEDE' ? `${METODOS[c.pago.metodo]?.corto} · ` : ''}{PAGOS[c.pago.estado][0]}</span>}</td>
                <td className="num" onClick={(e) => e.stopPropagation()}><Accion c={c} compacto onCambio={cargar} /></td></tr>))}
          </tbody></table></div></div>
      {ficha && <FichaCita id={ficha} onClose={() => setFicha(null)} onCambio={cargar} />}
    </>
  )
}
