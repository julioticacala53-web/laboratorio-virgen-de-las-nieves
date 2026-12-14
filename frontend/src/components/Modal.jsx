import { useEffect, useRef } from 'react'
import { createPortal } from 'react-dom'
import { Icon } from './Icon.jsx'

/** Diálogo accesible (cierra con Esc o clic fuera). */
export default function Modal({ titulo, onClose, children, ancho = 560 }) {
  const ref = useRef(null)
  const cerrar = useRef(onClose)
  cerrar.current = onClose
  // Solo al abrir: enfoca el primer campo, bloquea el scroll y escucha Esc. No depende de onClose,
  // porque el padre lo crea de nuevo en cada render (cada tecla) y eso devolvía el foco al primer campo.
  useEffect(() => {
    const k = (e) => e.key === 'Escape' && cerrar.current()
    document.addEventListener('keydown', k)
    const prev = document.activeElement
    ref.current?.querySelector('input,select,textarea,button:not(.mx)')?.focus()
    document.body.style.overflow = 'hidden'
    return () => { document.removeEventListener('keydown', k); document.body.style.overflow = ''; prev?.focus?.() }
  }, [])
  // Se dibuja directo en <body>: así se ve encima de todo aunque se abra desde el menú del celular.
  return createPortal(
    <div className="modal-bg" onMouseDown={(e) => e.target === e.currentTarget && cerrar.current()}>
      <div className="modal card" role="dialog" aria-modal="true" aria-label={titulo} style={{ maxWidth: ancho }} ref={ref}>
        <header><h3>{titulo}</h3><button className="mx" onClick={onClose} aria-label="Cerrar"><Icon n="x" /></button></header>
        <div className="modal-body">{children}</div>
      </div>
    </div>,
    document.body,
  )
}
