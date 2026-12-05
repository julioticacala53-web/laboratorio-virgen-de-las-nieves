import { useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Icon } from '../components/Icon.jsx'
import { Footer } from '../components/PublicLayout.jsx'
import { useAnalisis } from '../useAnalisis.js'
import { soles } from '../api.js'

const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')

export default function Analisis() {
  const [params, setParams] = useSearchParams()
  const q = params.get('q') || ''
  const [cat, setCat] = useState('Todos')
  const { lista, error } = useAnalisis()
  const cats = useMemo(() => ['Todos', ...new Set((lista || []).map((a) => a.categoria))], [lista])
  // Búsqueda tolerante: cada palabra se compara por su raíz (tiroides → tiroideo, lípidos → lipídico)
  const raices = norm(q).split(/\s+/).filter((w) => w.length > 1).map((w) => (w.length > 5 ? w.slice(0, w.length - 2) : w))
  const filtrados = (lista || []).filter((a) => (cat === 'Todos' || a.categoria === cat) && raices.every((r) => norm(`${a.nombre} ${a.categoria} ${a.codigo} ${a.preparacion}`).includes(r)))
  return (
    <>
      <div className="pagehead"><div className="wrap">
        <h1 style={{ fontSize: 'clamp(30px,4vw,44px)' }}>Análisis y precios</h1>
        <p>Busca por nombre o filtra por área. Todos incluyen la toma de muestra en sede. También vamos a tu domicilio.</p>
        <div className="tools"><form className="find" onSubmit={(e) => e.preventDefault()}>
          <label><Icon n="search" /><input value={q} onChange={(e) => setParams(e.target.value ? { q: e.target.value } : {}, { replace: true })} placeholder="Ej. glucosa, tiroides, orina" aria-label="Buscar en el catálogo" /></label>
        </form></div>
      </div></div>
      <div className="wrap" style={{ paddingBottom: 70 }}>
        <div className="cats">{cats.map((c) => <button key={c} className={`chip ${c === cat ? 'on' : ''}`} onClick={() => setCat(c)}>{c}</button>)}</div>
        {error && <p className="err" style={{ display: 'block' }}>{error}</p>}
        <div className="rows">
          <div className="row th"><span>Análisis</span><span>Preparación</span><span>Entrega</span><span style={{ textAlign: 'right' }}>Precio</span><span /></div>
          {!lista && !error && <div className="empty">Cargando…</div>}
          {lista && !filtrados.length && <div className="empty">No encontramos “{q}”. Prueba con otro nombre o llámanos al (051) 32 1450.</div>}
          {filtrados.map((a) => (
            <div className="row" key={a.id}>
              <div className="n"><b>{a.nombre}</b><small>{a.categoria}</small></div>
              <div className="prep">{a.preparacion}{a.requiereOrden && <span className="tag mini">Requiere orden</span>}</div><div className="t">{a.entrega}</div>
              <div className="p">{soles(a.precio)}</div>
              <Link className="btn b-line go" to={`/cita?a=${a.id}`}>Reservar</Link>
            </div>
          ))}
        </div>
      </div>
      <Footer />
    </>
  )
}
