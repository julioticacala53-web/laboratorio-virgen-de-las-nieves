import { useEffect, useRef, useState } from 'react'

/*
 * Efectos sobrios del inicio. Sin librerías: IntersectionObserver, scroll y CSS.
 * Si la persona pidió "reducir movimiento" en su sistema, todo queda quieto y visible.
 */
export const quieto = () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches

/** Marca con la clase "in" a cada [data-rv] dentro de `raiz` cuando entra en pantalla. */
export function useRevelar(raiz) {
  useEffect(() => {
    const els = raiz.current?.querySelectorAll('[data-rv]') ?? []
    if (quieto() || !('IntersectionObserver' in window)) { els.forEach((e) => e.classList.add('visto')); return }
    const io = new IntersectionObserver((ents) => ents.forEach((en) => {
      if (en.isIntersecting) { en.target.classList.add('visto'); io.unobserve(en.target) }
    }), { rootMargin: '0px 0px -12% 0px', threshold: 0.15 })
    els.forEach((e) => io.observe(e))
    return () => io.disconnect()
  })
}

/** Escribe en --p (0 a 1) cuánto se ha recorrido un elemento al hacer scroll. */
export function useProgreso(ref, { desde = 0.85, hasta = 0.35 } = {}) {
  useEffect(() => {
    const el = ref.current; if (!el) return
    if (quieto()) { el.style.setProperty('--p', 1); return }
    let raf = 0
    const medir = () => {
      raf = 0
      const r = el.getBoundingClientRect(), vh = window.innerHeight
      const inicio = vh * desde, fin = vh * hasta - r.height
      const p = Math.min(1, Math.max(0, (inicio - r.top) / (inicio - fin)))
      el.style.setProperty('--p', p.toFixed(4))
      el.dispatchEvent(new CustomEvent('progreso', { detail: p }))
    }
    const pedir = () => { if (!raf) raf = requestAnimationFrame(medir) }
    medir(); window.addEventListener('scroll', pedir, { passive: true }); window.addEventListener('resize', pedir)
    return () => { window.removeEventListener('scroll', pedir); window.removeEventListener('resize', pedir); cancelAnimationFrame(raf) }
  }, [ref, desde, hasta])
}

/**
 * Título que aparece palabra por palabra: de desenfocado a nítido.
 * partes: [['Tus análisis,'], ['con la claridad', 'em'], ['de la nieve.']]
 */
export function Palabras({ partes, as: Tag = 'h1', className = '', style, retraso = 0 }) {
  let i = 0
  return (
    <Tag className={`palabras ${className}`} style={style} data-rv aria-label={partes.map((p) => p[0]).join(' ')}>
      {partes.map(([txt, estilo], k) => {
        const ws = txt.split(' ').map((w) => (
          <span className="w" key={i} aria-hidden="true" style={{ '--i': i++ + retraso }}><span>{w}</span></span>))
        const sep = k < partes.length - 1 ? ' ' : ''
        return estilo === 'em' ? <em key={k}>{ws.reduce((a, b) => [a, ' ', b])}{sep}</em> : <span key={k}>{ws.reduce((a, b) => [a, ' ', b])}{sep}</span>
      })}
    </Tag>
  )
}

/** Frase grande que se ilumina palabra por palabra mientras se hace scroll. */
export function FraseLuz({ texto, resaltar = [] }) {
  const ref = useRef(null)
  const palabras = texto.split(' ')
  const [n, setN] = useState(quieto() ? palabras.length : 0)
  useProgreso(ref, { desde: 0.9, hasta: 0.55 })
  useEffect(() => {
    const el = ref.current; if (!el) return
    const f = (e) => setN(Math.round(e.detail * palabras.length))
    el.addEventListener('progreso', f); return () => el.removeEventListener('progreso', f)
  }, [palabras.length])
  return (
    <p ref={ref} className="frase-luz" aria-label={texto}>
      {palabras.map((w, i) => (
        <span key={i} aria-hidden="true" className={`${i < n ? 'on' : ''} ${resaltar.includes(i) ? 'hl' : ''}`}>{w} </span>))}
    </p>
  )
}

/** Cinta que corre sola (se duplica el contenido para que el bucle no tenga salto). */
export function Cinta({ items, invertir = false }) {
  if (!items?.length) return null
  const fila = items.map((t, i) => <span key={i}>{t}<i aria-hidden="true" /></span>)
  return (
    <div className={`cinta ${invertir ? 'inv' : ''}`} aria-label={items.join(', ')}>
      <div className="cinta-track" aria-hidden="true">{fila}{fila}</div>
    </div>
  )
}

/** Número que cuenta desde 0 cuando aparece en pantalla. */
export function Contador({ hasta, decimales = 0, antes = '', despues = '' }) {
  const ref = useRef(null)
  const [v, setV] = useState(quieto() ? hasta : 0)
  useEffect(() => {
    if (quieto()) return
    const el = ref.current
    const io = new IntersectionObserver(([en]) => {
      if (!en.isIntersecting) return
      io.disconnect()
      const t0 = performance.now(), dur = 1400
      const paso = (t) => {
        const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3)
        setV(hasta * e); if (k < 1) requestAnimationFrame(paso)
      }
      requestAnimationFrame(paso)
    }, { threshold: 0.6 })
    io.observe(el); return () => io.disconnect()
  }, [hasta])
  return <span ref={ref}>{antes}{v.toFixed(decimales)}{despues}</span>
}
