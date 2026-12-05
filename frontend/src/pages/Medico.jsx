import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import { Icon } from '../components/Icon.jsx'
import { ESTADOS, api, fecha } from '../api.js'

/** RF-06: el médico solo ve los casos que el laboratorio le asignó. */
export default function Medico() {
  const { perfil } = useAuth()
  const [q, setQ] = useState('')
  const [filtro, setFiltro] = useState('todos')
  const [lista, setLista] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    const t = setTimeout(() => api(`/medico/casos?q=${encodeURIComponent(q)}`).then(setLista).catch((e) => setError(e.message)), 250)
    return () => clearTimeout(t)
  }, [q])
  const filas = (lista || []).filter((r) => filtro === 'todos' || (filtro === 'listos' ? r.estado === 'PUBLICADA' : filtro === 'alerta' ? r.fueraDeRango > 0 : r.estado !== 'PUBLICADA'))
  const n = (f) => (lista || []).filter(f).length
  return (
    <>
      <div className="mh"><div><h1 className="h2">Hola, {perfil.nombre}</h1><p>{perfil.especialidad} · CMP {perfil.cmp}. Casos que el laboratorio te asignó.</p></div>
        <form className="find" style={{ boxShadow: 'none', minWidth: 280 }} onSubmit={(e) => e.preventDefault()}>
          <label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Buscar por DNI, nombre u orden" aria-label="Buscar paciente" /></label></form></div>
      <div className="kpis k3">
        <div className="card kpi"><small>Casos asignados</small><b>{lista ? lista.length : '–'}</b><span>en total</span></div>
        <div className="card kpi"><small>Resultados listos</small><b>{lista ? n((r) => r.estado === 'PUBLICADA') : '–'}</b><span>validados y publicados</span></div>
        <div className="card kpi alerta"><small>Con valores fuera de rango</small><b>{lista ? n((r) => r.fueraDeRango > 0) : '–'}</b><span>revisar con prioridad</span></div>
      </div>
      {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
      <div className="card tcard"><div className="th2"><h3>Mis casos</h3>
        <div className="seg-w">{[['todos', 'Todos'], ['listos', 'Listos'], ['proceso', 'En proceso'], ['alerta', 'Fuera de rango']].map(([k, t]) => <button key={k} className={`chip ${filtro === k ? 'on' : ''}`} onClick={() => setFiltro(k)}>{t}</button>)}</div></div>
        <div className="tscroll"><table><thead><tr><th>Paciente</th><th className="hide-s">Análisis</th><th className="hide-s">Fecha</th><th>Estado</th><th /></tr></thead>
          <tbody>
            {!lista && !error && <tr><td colSpan={5} className="loading">Cargando…</td></tr>}
            {lista && !filas.length && <tr><td colSpan={5} className="loading">{lista.length ? 'Sin casos con ese filtro.' : 'Aún no tienes casos asignados. El laboratorio te avisará por correo.'}</td></tr>}
            {filas.map((r) => (
              <tr key={r.citaId}><td><b>{r.paciente}</b><div className="muted sm">DNI {r.dni} · {r.edad} años · {r.codigo}</div></td><td className="hide-s">{r.analisis}</td><td className="hide-s">{fecha(r.fecha)}</td>
                <td>{r.estado === 'PUBLICADA'
                  ? (r.fueraDeRango ? <span className="st bad">{r.fueraDeRango} fuera de rango</span> : <span className="st ok">Normal</span>)
                  : <span className={`st ${ESTADOS[r.estado][1]}`}>{r.etiqueta}</span>}</td>
                <td className="num">{r.estado === 'PUBLICADA' && <Link className="btn b-ghost sm-btn" to={`/resultados/${r.citaId}`}>Abrir</Link>}</td></tr>))}
          </tbody></table></div></div>
    </>
  )
}
