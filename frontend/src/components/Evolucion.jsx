import { useEffect, useRef, useState } from 'react'
import { fecha } from '../api.js'

/** Gráfico de línea de una prueba en el tiempo, con la franja del rango normal. */
export default function Evolucion({ series }) {
  const [idx, setIdx] = useState(0)
  const [w, setW] = useState(600)
  const [hover, setHover] = useState(null)
  const box = useRef(null)
  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setW(e.contentRect.width))
    if (box.current) ro.observe(box.current)
    return () => ro.disconnect()
  }, [])
  if (!series?.length) return null
  series = [...series].sort((a, b) => b.puntos.some((p) => p.bandera) - a.puntos.some((p) => p.bandera))
  const s = series[Math.min(idx, series.length - 1)]
  const H = 230, P = { t: 18, r: 56, b: 30, l: 40 }
  const vals = s.puntos.map((p) => p.valor).concat([s.refMin, s.refMax].filter((v) => v != null))
  let lo = Math.min(...vals), hi = Math.max(...vals)
  const pad = (hi - lo || hi || 1) * 0.18; lo -= pad; hi += pad
  const t0 = new Date(s.puntos[0].fecha).getTime(), t1 = new Date(s.puntos.at(-1).fecha).getTime()
  const x = (f) => P.l + ((new Date(f).getTime() - t0) / (t1 - t0 || 1)) * (w - P.l - P.r)
  const y = (v) => P.t + (1 - (v - lo) / (hi - lo)) * (H - P.t - P.b)
  const path = s.puntos.map((p, i) => `${i ? 'L' : 'M'}${x(p.fecha).toFixed(1)},${y(p.valor).toFixed(1)}`).join('')
  const ticks = [lo + pad, (lo + hi) / 2, hi - pad].map((v) => Math.round(v * 10) / 10)
  const ult = s.puntos.at(-1)
  const near = (ev) => {
    const r = box.current.getBoundingClientRect(), mx = ev.clientX - r.left
    let best = 0
    s.puntos.forEach((p, i) => { if (Math.abs(x(p.fecha) - mx) < Math.abs(x(s.puntos[best].fecha) - mx)) best = i })
    setHover(best)
  }
  const hp = hover != null ? s.puntos[hover] : null
  return (
    <div className="card evo">
      <div className="th2" style={{ border: 0, padding: '18px 20px 6px' }}>
        <div><h3>Tu evolución</h3><p className="muted sm">{s.prueba} en <span className="mono">{s.unidad}</span> · la franja verde es el rango de referencia</p></div>
        <div className="seg-w">{series.map((x2, i) => <button key={x2.prueba} className={`chip ${i === idx ? 'on' : ''}`} onClick={() => { setIdx(i); setHover(null) }}>{x2.prueba}</button>)}</div>
      </div>
      <div className="fig" ref={box} style={{ height: H }} onMouseMove={near} onMouseLeave={() => setHover(null)}>
        {w > 200 && <svg width={w} height={H} role="img" aria-label={`Evolución de ${s.prueba}`}>
          {s.refMin != null && s.refMax != null && <rect x={P.l} width={w - P.l - P.r} y={y(s.refMax)} height={y(s.refMin) - y(s.refMax)} fill="#E5EEDA" />}
          {ticks.map((t) => <g key={t}><line x1={P.l} x2={w - P.r} y1={y(t)} y2={y(t)} stroke="#EADFCB" /><text x={P.l - 8} y={y(t) + 4} textAnchor="end" fontSize="12" fill="#75634E" fontFamily="var(--mono)">{t}</text></g>)}
          <path d={path} fill="none" stroke="#1A1008" strokeWidth="1.5" strokeLinejoin="round" />
          {hp && <line x1={x(hp.fecha)} x2={x(hp.fecha)} y1={P.t} y2={H - P.b} stroke="#A8977F" strokeDasharray="3 3" />}
          {s.puntos.map((p, i) => <circle key={i} cx={x(p.fecha)} cy={y(p.valor)} r={hover === i ? 6 : 4.5} fill={p.bandera ? '#B4502A' : '#1A1008'} stroke="#FFFBF4" strokeWidth="2" />)}
          <text x={x(ult.fecha) + 10} y={y(ult.valor) + 4} fontSize="13" fontWeight="700" fill="#1A1008" fontFamily="var(--mono)">{ult.valor}</text>
          {w > 420 && s.puntos.map((p, i) => <text key={'d' + i} x={x(p.fecha)} y={H - 8} textAnchor={i === 0 ? 'start' : i === s.puntos.length - 1 ? 'end' : 'middle'} fontSize="12" fill="#75634E" fontFamily="var(--mono)">{fecha(p.fecha).slice(0, 5)}</text>)}
        </svg>}
        {hp && <div className="tip" style={{ left: Math.min(Math.max(x(hp.fecha), 70), w - 70), top: y(hp.valor) - 12 }}>
          <b>{hp.valor} {s.unidad}</b><span>{fecha(hp.fecha)}{hp.bandera ? ' · fuera de rango' : ''}</span></div>}
      </div>
    </div>
  )
}
