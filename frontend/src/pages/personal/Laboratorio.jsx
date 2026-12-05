import { useCallback, useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useAuth } from '../../auth.jsx'
import { ESTADOS, api, fecha, hora } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import { useToast } from '../../components/Toast.jsx'

const bandera = (v, min, max) => v === '' || v == null || isNaN(Number(v)) ? 0 : min != null && Number(v) < min ? -1 : max != null && Number(v) > max ? 1 : 0
const rango = (p) => p.refMin != null && p.refMax != null ? `${p.refMin} – ${p.refMax}` : p.refMax != null ? `< ${p.refMax}` : p.refMin != null ? `> ${p.refMin}` : '—'

/** Bandeja del laboratorio: cargar resultados (plantilla por análisis) y validarlos con doble verificación. */
export default function Laboratorio() {
  const { perfil } = useAuth()
  const toast = useToast()
  const [params, setParams] = useSearchParams()
  const sel = params.get('cita')
  const [bandeja, setBandeja] = useState(null)
  const [pl, setPl] = useState(null)
  const [valores, setValores] = useState({})
  const [obs, setObs] = useState('')
  const [editar, setEditar] = useState(false)
  const [nota, setNota] = useState('')
  const [devolver, setDevolver] = useState(false)
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState('')

  const cargar = useCallback(() => api('/personal/bandeja').then(setBandeja).catch((e) => setError(e.message)), [])
  useEffect(() => { cargar() }, [cargar])
  useEffect(() => {
    setPl(null); setError(''); setEditar(false); setDevolver(false); setNota('')
    if (!sel) return
    api(`/personal/citas/${sel}/plantilla`).then((p) => {
      setPl(p); setObs(p.observacion || '')
      const v = {}; p.grupos.forEach((g) => g.parametros.forEach((x) => { v[x.prueba] = x.valor ?? '' })); setValores(v)
    }).catch((e) => setError(e.message))
  }, [sel])

  const elegir = (id) => setParams(id ? { cita: id } : {})
  const params2 = pl ? pl.grupos.flatMap((g) => g.parametros) : []
  const completos = params2.filter((p) => valores[p.prueba] !== '' && valores[p.prueba] != null && !isNaN(Number(valores[p.prueba])))
  const fuera = params2.filter((p) => bandera(valores[p.prueba], p.refMin, p.refMax) !== 0).length

  const guardar = async (e) => {
    e.preventDefault(); setError('')
    if (completos.length < params2.length) return setError(`Faltan ${params2.length - completos.length} valores por completar`)
    setEnviando(true)
    try {
      const items = params2.map((p) => ({ prueba: p.prueba, valor: Number(valores[p.prueba]), unidad: p.unidad, refMin: p.refMin, refMax: p.refMax }))
      await api(`/personal/citas/${sel}/resultado`, { method: 'PUT', body: { items, observacion: obs || null } })
      toast('Resultados guardados. Pendientes de validación por otro profesional.')
      cargar(); setPl({ ...pl, estado: 'EN_VALIDACION', registradoPor: perfil.nombre }); setEditar(false)
    } catch (err) { setError(err.message) } finally { setEnviando(false) }
  }
  const validar = async () => {
    setError(''); setEnviando(true)
    try { const r = await api(`/personal/citas/${sel}/validar`, { method: 'POST' }); toast(`Publicado · código ${r.codigoVerificacion}. Se avisó al paciente.`); elegir(null); cargar() }
    catch (err) { setError(err.message) } finally { setEnviando(false) }
  }
  const enviarDevolucion = async () => {
    setEnviando(true)
    try { await api(`/personal/citas/${sel}/devolver`, { method: 'POST', body: { nota } }); toast('Devuelto a análisis'); elegir(null); cargar() }
    catch (err) { setError(err.message) } finally { setEnviando(false) }
  }

  const grupos = [['Por validar', (bandeja || []).filter((c) => c.estado === 'EN_VALIDACION')], ['En análisis', (bandeja || []).filter((c) => c.estado === 'EN_ANALISIS')], ['Muestras recibidas', (bandeja || []).filter((c) => c.estado === 'RECIBIDA')]]
  const soloLectura = pl?.estado === 'EN_VALIDACION' && !editar
  const editable = pl && (pl.estado === 'EN_ANALISIS' || editar)

  return (
    <>
      <div className="mh"><div><h1 className="h2">Laboratorio</h1><p>Carga los resultados con la plantilla de cada análisis. Otro profesional los valida antes de publicarlos.</p></div></div>
      <div className="lab">
        <div className="card lab-list">
          {!bandeja && <p className="loading">Cargando…</p>}
          {bandeja?.length === 0 && <p className="loading">No hay muestras en el laboratorio. 🎉</p>}
          {grupos.map(([t, l]) => l.length > 0 && (
            <div key={t}><h4>{t} <span>{l.length}</span></h4>
              {l.map((c) => (
                <button key={c.id} className={`lab-item ${String(c.id) === sel ? 'on' : ''}`} onClick={() => elegir(c.id)}>
                  <b>{c.paciente}</b><small>{c.codigoMuestra || c.codigo} · {fecha(c.fechaHora)} {hora(c.fechaHora)}</small>
                  <small className="muted">{c.analisis.map((a) => a.nombre).join(', ')}</small>
                </button>))}
            </div>))}
        </div>
        <div className="card lab-ed">
          {!sel && <div className="empty"><Icon n="micro" style={{ width: 40, height: 40 }} /><p style={{ marginTop: 10 }}>Elige una muestra de la lista.</p></div>}
          {sel && !pl && !error && <p className="loading">Cargando plantilla…</p>}
          {sel && error && !pl && <p className="err" style={{ display: 'block', margin: 20 }}>{error}</p>}
          {pl && (
            <form onSubmit={guardar}>
              <div className="lab-h"><div><h3>{pl.paciente}</h3><p className="muted sm">Orden {pl.codigo}{pl.codigoMuestra ? ` · Muestra ${pl.codigoMuestra}` : ''}</p></div>
                <span className={`st ${ESTADOS[pl.estado][1]}`}>{ESTADOS[pl.estado][0]}</span></div>
              {pl.estado === 'RECIBIDA' && <div className="warn-msg" style={{ margin: 18 }}>Primero marca la muestra como «En análisis» desde la agenda.</div>}
              {pl.registradoPor && pl.estado === 'EN_VALIDACION' && <div className="info-msg"><Icon n="info" />Registrado por <b>{pl.registradoPor}</b>. {pl.registradoPor === perfil.nombre && perfil.rol !== 'ADMIN' ? 'Otro profesional debe validarlo (doble verificación).' : 'Revisa los valores y valida.'}</div>}
              {pl.grupos.map((g) => (
                <fieldset key={g.analisis} className="grp"><legend>{g.analisis}</legend>
                  {g.parametros.map((p) => { const b = bandera(valores[p.prueba], p.refMin, p.refMax); return (
                    <div className="par" key={p.prueba}>
                      <label htmlFor={'v-' + p.prueba}>{p.prueba}<small>Ref. {rango(p)} {p.unidad}</small></label>
                      <div className="par-in"><input id={'v-' + p.prueba} className={`in ${b ? 'fuera' : ''}`} inputMode="decimal" value={valores[p.prueba] ?? ''} readOnly={!editable}
                        onChange={(e) => setValores({ ...valores, [p.prueba]: e.target.value.replace(',', '.').replace(/[^0-9.-]/g, '') })} />
                        <span className="u">{p.unidad}</span>{b !== 0 && <span className="st bad">{b > 0 ? 'Alto' : 'Bajo'}</span>}</div>
                    </div>) })}
                </fieldset>))}
              <div style={{ padding: '0 20px' }}><label className="lbl" htmlFor="obs">Observación (opcional)</label>
                <input className="in" id="obs" value={obs} onChange={(e) => setObs(e.target.value)} readOnly={!editable} maxLength={500} placeholder="Ej. Muestra ligeramente hemolizada" /></div>
              {error && <p className="err" style={{ display: 'block', margin: '14px 20px 0' }} role="alert">{error}</p>}
              <div className="lab-f">
                <span className="muted sm">{completos.length}/{params2.length} valores · {fuera ? <b className="bad-txt">{fuera} fuera de rango</b> : 'todo en rango'}</span>
                {editable && <button className="btn b-blue" disabled={enviando}>{enviando ? 'Guardando…' : 'Guardar y enviar a validación'}</button>}
                {soloLectura && <>
                  <button type="button" className="btn b-line" onClick={() => setEditar(true)}><Icon n="edit" />Corregir</button>
                  <button type="button" className="btn b-line" onClick={() => setDevolver(!devolver)}>Devolver</button>
                  <button type="button" className="btn b-red" onClick={validar} disabled={enviando}><Icon n="shield" />Validar y publicar</button></>}
              </div>
              {devolver && <div className="dev"><input className="in" value={nota} onChange={(e) => setNota(e.target.value)} placeholder="¿Qué se debe repetir o revisar?" maxLength={300} />
                <button type="button" className="btn b-red" disabled={!nota.trim() || enviando} onClick={enviarDevolucion}>Devolver a análisis</button></div>}
              {pl.estado === 'PUBLICADA' && <p style={{ padding: 20 }}><Link className="lnk" to={`/resultados/${pl.citaId}`}>Ver informe publicado</Link></p>}
            </form>
          )}
        </div>
      </div>
    </>
  )
}
