import { useEffect, useState } from 'react'
import { Icon } from './Icon.jsx'

/** Botón de letra grande (accesibilidad para personas mayores, RNF-05). Se recuerda en el navegador. */
export default function TamanoTexto({ oscuro }) {
  const [grande, setGrande] = useState(() => localStorage.getItem('vn_texto') === 'grande')
  useEffect(() => {
    document.documentElement.classList.toggle('grande', grande)
    localStorage.setItem('vn_texto', grande ? 'grande' : 'normal')
  }, [grande])
  return (
    <button type="button" className={`tt ${oscuro ? 'dk' : ''} ${grande ? 'on' : ''}`} onClick={() => setGrande(!grande)}
      aria-pressed={grande} title={grande ? 'Letra normal' : 'Letra grande'} aria-label={grande ? 'Usar letra normal' : 'Usar letra grande'}>
      <Icon n="text" /><span>{grande ? 'A−' : 'A+'}</span>
    </button>
  )
}
