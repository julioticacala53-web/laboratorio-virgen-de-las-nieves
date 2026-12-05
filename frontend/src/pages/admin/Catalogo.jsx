import { useCallback, useEffect, useState } from 'react'
import { api, soles } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Modal from '../../components/Modal.jsx'
import { useToast } from '../../components/Toast.jsx'

const NUEVO = { codigo: '', nombre: '', categoria: '', precio: '', entrega: 'Mismo día', preparacion: 'No requiere ayuno', ayunoHoras: 0, requiereOrden: false, activo: true, parametros: [{ nombre: '', unidad: '', refMin: '', refMax: '' }] }
const n = (v) => (v === '' || v == null ? null : Number(v))

/** Mantenimiento del catálogo: precios, preparación y parámetros con sus rangos de referencia. */
export default function Catalogo() {
  const toast = useToast()
  const [lista, setLista] = useState(null)
  const [ed, setEd] = useState(null)
  const [error, setError] = useState('')
  const cargar = useCallback(() => api('/admin/catalogo').then(setLista).catch((e) => toast(e.message)), [toast])
  useEffect(() => { cargar() }, [cargar])
  const set = (k) => (e) => setEd({ ...ed, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })
  const setP = (i, k, v) => setEd({ ...ed, parametros: ed.parametros.map((p, j) => (j === i ? { ...p, [k]: v } : p)) })
  const guardar = async (e) => {
    e.preventDefault(); setError('')
    const body = { ...ed, codigo: ed.codigo.toUpperCase(), precio: Number(ed.precio), ayunoHoras: Number(ed.ayunoHoras) || 0, parametros: ed.parametros.filter((p) => p.nombre.trim()).map((p) => ({ ...p, refMin: n(p.refMin), refMax: n(p.refMax) })) }
    try { await api(ed.id ? `/admin/catalogo/${ed.id}` : '/admin/catalogo', { method: ed.id ? 'PUT' : 'POST', body }); toast('Catálogo actualizado'); setEd(null); cargar() }
    catch (err) { setError(err.message) }
  }
  return (
    <>
      <div className="mh"><div><h1 className="h2">Catálogo de análisis</h1><p>Lo que ves aquí es lo que el público ve en «Análisis y precios». Cada cambio queda en la auditoría.</p></div>
        <button className="btn b-red" onClick={() => { setEd(NUEVO); setError('') }}><Icon n="plus" />Nuevo análisis</button></div>
      <div className="card tcard"><div className="tscroll"><table><thead><tr><th>Análisis</th><th className="hide-s">Preparación</th><th className="hide-s">Parámetros</th><th className="num">Precio</th><th /></tr></thead>
        <tbody>
          {!lista && <tr><td colSpan={5} className="loading">Cargando…</td></tr>}
          {lista?.map((a) => (
            <tr key={a.id} className={a.activo ? '' : 'off'}><td><b>{a.nombre}</b><div className="muted sm">{a.codigo} · {a.categoria} · {a.entrega}{a.requiereOrden ? ' · requiere orden' : ''}{a.activo ? '' : ' · INACTIVO'}</div></td>
              <td className="hide-s sm">{a.preparacion}</td><td className="hide-s sm muted">{a.parametros.map((p) => p.nombre).join(', ')}</td>
              <td className="num"><b>{soles(a.precio)}</b></td>
              <td className="num"><button className="btn b-ghost sm-btn" onClick={() => { setEd({ ...a, parametros: a.parametros.map((p) => ({ ...p, refMin: p.refMin ?? '', refMax: p.refMax ?? '' })) }); setError('') }}><Icon n="edit" />Editar</button></td></tr>))}
        </tbody></table></div></div>
      {ed && <Modal titulo={ed.id ? `Editar ${ed.nombre}` : 'Nuevo análisis'} onClose={() => setEd(null)} ancho={720}>
        <form onSubmit={guardar} className="fgrid">
          {error && <div className="err full" style={{ display: 'block' }} role="alert">{error}</div>}
          <div><label className="lbl" htmlFor="aC">Código</label><input className="in" id="aC" value={ed.codigo} onChange={(e) => setEd({ ...ed, codigo: e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 10) })} required /></div>
          <div><label className="lbl" htmlFor="aCat">Categoría</label><input className="in" id="aCat" list="cats" value={ed.categoria} onChange={set('categoria')} required maxLength={60} />
            <datalist id="cats">{[...new Set((lista || []).map((a) => a.categoria))].map((c) => <option key={c} value={c} />)}</datalist></div>
          <div className="full"><label className="lbl" htmlFor="aN">Nombre</label><input className="in" id="aN" value={ed.nombre} onChange={set('nombre')} required maxLength={120} /></div>
          <div><label className="lbl" htmlFor="aP">Precio (S/)</label><input className="in" id="aP" type="number" min="0" max="9999" step="0.5" value={ed.precio} onChange={set('precio')} required /></div>
          <div><label className="lbl" htmlFor="aE">Entrega</label><input className="in" id="aE" value={ed.entrega} onChange={set('entrega')} required maxLength={40} /></div>
          <div><label className="lbl" htmlFor="aPr">Preparación</label><input className="in" id="aPr" value={ed.preparacion} onChange={set('preparacion')} required maxLength={160} /></div>
          <div><label className="lbl" htmlFor="aAy">Horas de ayuno</label><input className="in" id="aAy" type="number" min="0" max="14" value={ed.ayunoHoras} onChange={set('ayunoHoras')} /></div>
          <label className="check"><input type="checkbox" checked={ed.requiereOrden} onChange={set('requiereOrden')} /><span>Requiere orden médica</span></label>
          <label className="check"><input type="checkbox" checked={ed.activo} onChange={set('activo')} /><span>Visible en el catálogo</span></label>
          <div className="full"><span className="lbl">Parámetros y valores de referencia</span>
            {ed.parametros.map((p, i) => (
              <div className="prm" key={i}>
                <input className="in" placeholder="Parámetro" value={p.nombre} onChange={(e) => setP(i, 'nombre', e.target.value)} aria-label="Parámetro" maxLength={100} />
                <input className="in" placeholder="Unidad" value={p.unidad} onChange={(e) => setP(i, 'unidad', e.target.value)} aria-label="Unidad" maxLength={30} />
                <input className="in" placeholder="Mín." inputMode="decimal" value={p.refMin} onChange={(e) => setP(i, 'refMin', e.target.value)} aria-label="Mínimo" />
                <input className="in" placeholder="Máx." inputMode="decimal" value={p.refMax} onChange={(e) => setP(i, 'refMax', e.target.value)} aria-label="Máximo" />
                <button type="button" className="x" onClick={() => setEd({ ...ed, parametros: ed.parametros.filter((_, j) => j !== i) })} aria-label="Quitar">✕</button>
              </div>))}
            <button type="button" className="btn b-ghost sm-btn" onClick={() => setEd({ ...ed, parametros: [...ed.parametros, { nombre: '', unidad: '', refMin: '', refMax: '' }] })}><Icon n="plus" />Agregar parámetro</button></div>
          <div className="modal-acts full"><button className="btn b-red">Guardar</button></div>
        </form></Modal>}
    </>
  )
}
