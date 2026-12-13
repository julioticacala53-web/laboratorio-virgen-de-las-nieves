import { useMemo } from 'react'

/**
 * Curvas de nivel del nevado: el único adorno del sitio.
 * Se generan con una función determinista (siempre el mismo dibujo) y se trazan con curvas suaves.
 */
function curva(pts) {
  // Catmull-Rom cerrada → Bézier cúbica
  let d = `M${pts[0][0].toFixed(1)},${pts[0][1].toFixed(1)}`
  for (let i = 0; i < pts.length; i++) {
    const p0 = pts[(i - 1 + pts.length) % pts.length], p1 = pts[i], p2 = pts[(i + 1) % pts.length], p3 = pts[(i + 2) % pts.length]
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6]
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6]
    d += `C${c1[0].toFixed(1)},${c1[1].toFixed(1)} ${c2[0].toFixed(1)},${c2[1].toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`
  }
  return d + 'Z'
}

export default function Topo({ className = 'topo', lineas = 16, semilla = 1, cumbre = [560, 380] }) {
  const paths = useMemo(() => {
    const out = []
    const N = 72
    for (let k = 1; k <= lineas; k++) {
      const pts = []
      for (let j = 0; j < N; j++) {
        const t = (j / N) * Math.PI * 2
        const r = k * 34
          + 22 * Math.sin(3 * t + semilla + k * 0.21)
          + 14 * Math.sin(5 * t + semilla * 2 - k * 0.13)
          + 9 * Math.sin(8 * t - semilla + k * 0.37)
          + k * 6 * Math.sin(t + 0.9)       // ladera más larga hacia un lado
        pts.push([cumbre[0] + Math.cos(t) * r * 1.35, cumbre[1] + Math.sin(t) * r * 0.82])
      }
      out.push(curva(pts))
    }
    return out
  }, [lineas, semilla, cumbre])
  return (
    <svg className={className} viewBox="0 0 1120 760" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1">
      {paths.map((d, i) => <path key={i} d={d} pathLength="1" style={{ '--i': i }} strokeWidth={i % 4 === 3 ? 1.4 : 0.8} />)}
    </svg>
  )
}
