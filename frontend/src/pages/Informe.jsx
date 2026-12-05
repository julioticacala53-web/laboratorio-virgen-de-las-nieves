import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { HOME, useAuth } from '../auth.jsx'
import { Icon } from '../components/Icon.jsx'
import { Escala } from './Inicio.jsx'
import { api, fecha, fechaHora } from '../api.js'

const BASE = { PACIENTE: '/paciente', MEDICO: '/medico', PERSONAL: '/personal', ADMIN: '/personal' }
const rango = (i) => i.refMin != null && i.refMax != null ? `${i.refMin} – ${i.refMax}` : i.refMax != null ? `menor de ${i.refMax}` : i.refMin != null ? `mayor de ${i.refMin}` : 'sin rango'

/** Lectura en lenguaje simple (sin interpretar clínicamente): dónde cae el valor respecto al rango. */
function lectura(i) {
  if (i.bandera > 0) { const d = ((i.valor - i.refMax) / i.refMax) * 100; return `${d < 10 ? 'Ligeramente' : 'Claramente'} por encima del rango (+${Math.round(d)} %)` }
  if (i.bandera < 0) { const d = ((i.refMin - i.valor) / i.refMin) * 100; return `${d < 10 ? 'Ligeramente' : 'Claramente'} por debajo del rango (−${Math.round(d)} %)` }
  return i.refMin == null && i.refMax == null ? 'Sin valor de referencia' : 'Dentro del rango de referencia'
}
function limites(i) {
  const lo0 = i.refMin ?? 0, hi0 = i.refMax ?? (i.refMin ? i.refMin * 2 : Math.max(1, i.valor * 2))
  const span = hi0 - lo0 || 1
  return { lo: Math.min(lo0 - span * 0.35, i.valor - span * 0.1), hi: Math.max(hi0 + span * 0.35, i.valor + span * 0.1) }
}

export default function Informe() {
  const { citaId } = useParams()
  const { perfil } = useAuth()
  const [inf, setInf] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => { api(`${BASE[perfil.rol]}/resultados/${citaId}`).then(setInf).catch((e) => setError(e.message)) }, [citaId, perfil.rol])
  const pdf = `/api${BASE[perfil.rol]}/resultados/${citaId}/pdf`
  const volver = ['ADMIN', 'PERSONAL'].includes(perfil.rol) ? '/personal/laboratorio' : HOME[perfil.rol]

  return (
    <>
      <div className="mh"><div><Link to={volver} className="sm muted" style={{ textDecoration: 'none' }}>← Volver</Link><h1 className="h2" style={{ marginTop: 12 }}>Informe de resultados</h1></div>
        {inf?.publicado && <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <a className="btn b-line" href={pdf} target="_blank" rel="noopener"><Icon n="eye" />Ver PDF</a>
          <a className="btn b-blue" href={pdf} download={`Resultado-${inf.codigo}.pdf`}><Icon n="dl" />Descargar PDF</a></div>}</div>
      {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
      {!inf && !error && <p className="loading">Cargando informe…</p>}
      {inf && (
        <article className="card rep">
          {!inf.publicado && <div className="borrador"><Icon n="info" />Borrador pendiente de validación: el paciente aún no puede verlo.</div>}
          <div className="rh"><div style={{ display: 'flex', gap: 14, alignItems: 'center' }}><svg width="34" height="34" aria-hidden="true"><use href="#mark" /></svg>
            <div><b>Laboratorio Clínico Virgen de las Nieves</b><div className="muted xs mono">ORDEN {inf.codigo}{inf.codigoMuestra ? ` · MUESTRA ${inf.codigoMuestra}` : ''}</div></div></div>
            <span className={`st ${inf.fueraDeRango ? 'wait' : 'ok'}`} style={{ alignSelf: 'center' }}>{inf.fueraDeRango ? `${inf.fueraDeRango} fuera de rango` : 'Todo en rango'}</span></div>
          <div className="pd"><div><small>Paciente</small><b>{inf.paciente}</b></div><div><small>DNI · Edad</small><b className="mono">{inf.dni} · {inf.edad} a</b></div>
            <div><small>Toma</small><b className="mono">{fecha(inf.fechaToma)}</b></div><div><small>Médico</small><b>{inf.medico || '—'}</b></div></div>
          <h2 className="an-name">{inf.analisis}</h2>
          <div className="resumen"><Icon n="info" /><span>{inf.fueraDeRango
            ? `${inf.fueraDeRango} de ${inf.items.length} valores están fuera del rango de referencia. Un valor fuera de rango no siempre significa un problema: revísalo con tu médico.`
            : `Los ${inf.items.length} valores están dentro del rango de referencia.`}</span></div>
          <div className="items">
            {inf.items.map((i) => { const l = limites(i); const out = i.bandera !== 0; return (
              <div className="item" key={i.prueba}>
                <div className="nm"><b>{i.prueba}</b><small>Referencia: <span className="mono">{rango(i)}</span> {i.unidad !== '-' ? i.unidad : ''}</small></div>
                <div><div className={`vl ${out ? 'out' : ''}`}>{i.valor}<small>{i.unidad !== '-' ? i.unidad : ''}</small></div><div className={`lect ${out ? 'out' : ''}`}>{lectura(i)}</div></div>
                <Escala valor={i.valor} min={i.refMin} max={i.refMax} lo={l.lo} hi={l.hi} />
                <div className="ant">{i.anterior != null ? <>{i.anterior}<em className={i.valor > i.anterior ? 'sube' : i.valor < i.anterior ? 'baja' : ''}>{i.valor > i.anterior ? '↑' : i.valor < i.anterior ? '↓' : '='}</em><small>antes · {fecha(i.fechaAnterior)}</small></> : <small>sin resultado previo</small>}</div>
              </div>) })}
          </div>
          {inf.observacion && <p style={{ padding: '0 30px 18px' }}><b>Observación:</b> {inf.observacion}</p>}
          <div className="sign">
            {inf.publicado
              ? <div className="sm"><span className="eyebrow">Validado por</span><div style={{ fontFamily: 'var(--serif)', fontSize: 24, marginTop: 8 }}>{inf.validadoPor}</div>
                <div className="muted xs">{inf.validadoCargo} · {fechaHora(inf.validadoEn)} · registró {inf.registradoPor}</div></div>
              : <div className="sm muted">Registrado por {inf.registradoPor} · {fechaHora(inf.registradoEn)}</div>}
            {inf.publicado && <div className="xs muted" style={{ textAlign: 'right' }}>Código de verificación<div className="mono" style={{ fontSize: 17, color: 'var(--ink)', letterSpacing: '.08em' }}>{inf.codigoVerificacion}</div></div>}
          </div>
        </article>
      )}
    </>
  )
}
