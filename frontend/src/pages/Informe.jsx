import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { HOME, useAuth } from '../auth.jsx'
import { Icon } from '../components/Icon.jsx'
import { api, fecha, fechaHora } from '../api.js'

const BASE = { PACIENTE: '/paciente', MEDICO: '/medico', PERSONAL: '/personal', ADMIN: '/personal' }

// Posición del valor en la barra: el rango normal ocupa del 20% al 80%
function posicion({ valor, refMin, refMax }) {
  const lo = refMin ?? 0, hi = refMax ?? (refMin ? refMin * 2 : 1)
  return Math.max(4, Math.min(96, 20 + ((valor - lo) / (hi - lo || 1)) * 60))
}
const rango = (i) => i.refMin != null && i.refMax != null ? `${i.refMin} – ${i.refMax}` : i.refMax != null ? `< ${i.refMax}` : i.refMin != null ? `> ${i.refMin}` : '—'

export default function Informe() {
  const { citaId } = useParams()
  const { perfil } = useAuth()
  const [inf, setInf] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => { api(`${BASE[perfil.rol]}/resultados/${citaId}`).then(setInf).catch((e) => setError(e.message)) }, [citaId, perfil.rol])
  const pdf = `/api${BASE[perfil.rol]}/resultados/${citaId}/pdf`

  return (
    <>
      <div className="mh"><div><Link to={perfil.rol === 'ADMIN' || perfil.rol === 'PERSONAL' ? '/personal/laboratorio' : HOME[perfil.rol]} className="sm muted">← Volver</Link><h1 className="h2" style={{ marginTop: 8 }}>Informe de resultados</h1></div>
        {inf?.publicado && <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <a className="btn b-line" href={pdf} target="_blank" rel="noopener"><Icon n="eye" />Ver PDF</a>
          <a className="btn b-blue" href={pdf} download={`Resultado-${inf.codigo}.pdf`}><Icon n="dl" />Descargar PDF</a></div>}</div>
      {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
      {!inf && !error && <p className="loading">Cargando informe…</p>}
      {inf && (
        <div className="card rep">
          {!inf.publicado && <div className="borrador"><Icon n="info" />Borrador pendiente de validación: el paciente aún no puede verlo.</div>}
          <div className="rh"><div style={{ display: 'flex', gap: 12, alignItems: 'center' }}><svg width="44" height="44" aria-hidden="true"><use href="#mark" /></svg>
            <div><b>Laboratorio Clínico Virgen de las Nieves</b><div className="muted sm">Orden {inf.codigo}{inf.codigoMuestra ? ` · Muestra ${inf.codigoMuestra}` : ''}</div></div></div>
            <span className={`st ${inf.fueraDeRango ? 'bad' : 'ok'}`} style={{ alignSelf: 'center' }}>{inf.fueraDeRango ? `${inf.fueraDeRango} fuera de rango` : 'Todo en rango'}</span></div>
          <div className="pd"><div><small>Paciente</small><b>{inf.paciente}</b></div><div><small>DNI · Edad</small><b>{inf.dni} · {inf.edad} años</b></div>
            <div><small>Fecha de toma</small><b>{fecha(inf.fechaToma)}</b></div><div><small>Médico</small><b>{inf.medico || '—'}</b></div></div>
          <p className="an-name">{inf.analisis}</p>
          <div className="tscroll"><table><thead><tr><th>Prueba</th><th className="num">Resultado</th><th className="hide-s">Referencia</th><th className="hide-s">Posición</th><th className="hide-s num">Anterior</th></tr></thead>
            <tbody>{inf.items.map((i) => (
              <tr key={i.prueba}><td><b>{i.prueba}</b><div className="muted sm show-s">Ref. {rango(i)} {i.unidad}</div></td>
                <td className={`num val ${i.bandera ? 'hi' : ''}`}><b>{i.valor}</b> <span className="muted sm">{i.unidad}</span>{i.bandera > 0 && <> <span className="st bad">Alto</span></>}{i.bandera < 0 && <> <span className="st bad">Bajo</span></>}</td>
                <td className="hide-s muted">{rango(i)} {i.unidad}</td>
                <td className="hide-s"><div className="rng" aria-hidden="true"><i style={{ left: `${posicion(i)}%` }} /></div></td>
                <td className="hide-s num">{i.anterior != null ? <span className="prev" title={`Resultado del ${fecha(i.fechaAnterior)}`}>{i.anterior} <em className={i.valor > i.anterior ? 'sube' : i.valor < i.anterior ? 'baja' : ''}>{i.valor > i.anterior ? '▲' : i.valor < i.anterior ? '▼' : '='}</em><small>{fecha(i.fechaAnterior)}</small></span> : <span className="muted sm">—</span>}</td></tr>))}</tbody></table></div>
          {inf.observacion && <p style={{ padding: '16px 28px 0' }}><b>Observación:</b> {inf.observacion}</p>}
          <div className="sign">
            {inf.publicado
              ? <div className="sm"><Icon n="shield" style={{ verticalAlign: -5, color: 'var(--ok)' }} /> Validado por <b>{inf.validadoPor}</b>{inf.validadoCargo ? ` · ${inf.validadoCargo}` : ''} · {fechaHora(inf.validadoEn)}
                <div className="muted xs" style={{ marginTop: 4 }}>Registró: {inf.registradoPor} · Código de verificación <b className="mono">{inf.codigoVerificacion}</b></div></div>
              : <div className="sm muted">Registrado por {inf.registradoPor} · {fechaHora(inf.registradoEn)}</div>}
            <span className="sm muted">Interprete sus resultados con su médico.</span></div>
        </div>
      )}
    </>
  )
}
