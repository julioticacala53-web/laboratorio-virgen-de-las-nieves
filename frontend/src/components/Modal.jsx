import { useEffect, useRef } from 'react'
import { Icon } from './Icon.jsx'

/** Diálogo accesible (cierra con Esc o clic fuera). */
export default function Modal({ titulo, onClose, children, ancho = 560 }) {
  const ref = useRef(null)
  useEffect(() => {
    const k = (e) => e.key === 'Escape' && onClose()
    document.addEventListener('keydown', k)
    const prev = document.activeElement
    ref.current?.querySelector('input,select,textarea,button:not(.mx)')?.focus()
    document.body.style.overflow = 'hidden'
    return () => { document.removeEventListener('keydown', k); document.body.style.overflow = ''; prev?.focus?.() }
  }, [onClose])
  return (
    <div className="modal-bg" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal card" role="dialog" aria-modal="true" aria-label={titulo} style={{ maxWidth: ancho }} ref={ref}>
        <header><h3>{titulo}</h3><button className="mx" onClick={onClose} aria-label="Cerrar"><Icon n="x" /></button></header>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  )
}
