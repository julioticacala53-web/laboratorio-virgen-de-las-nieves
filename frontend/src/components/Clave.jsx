import { useState } from 'react'

/** Campo de contraseña con botón Mostrar y medidor de seguridad. */
export function nivelClave(p) {
  if (!p) return 0
  let n = 0
  if (p.length >= 8) n++
  if (p.length >= 12) n++
  if (/[a-záéíóúñ]/.test(p) && /[A-ZÁÉÍÓÚÑ]/.test(p)) n++
  if (/\d/.test(p) && /[^\w\s]/.test(p)) n++
  if (!/\d/.test(p) || !/\p{L}/u.test(p) || p.length < 8) n = Math.min(n, 1)
  return n
}
const TXT = ['', 'Débil', 'Aceptable', 'Buena', 'Muy segura']

export default function Clave({ id, value, onChange, label = 'Contraseña', medidor, autoComplete = 'current-password', autoFocus }) {
  const [ver, setVer] = useState(false)
  const n = nivelClave(value)
  return (
    <div>
      <label className="lbl" htmlFor={id}>{label}</label>
      <div className="pw"><input className="in" id={id} type={ver ? 'text' : 'password'} value={value} onChange={(e) => onChange(e.target.value)}
        autoComplete={autoComplete} required maxLength={72} autoFocus={autoFocus} aria-describedby={medidor ? id + '-ayuda' : undefined} />
        <button type="button" onClick={() => setVer(!ver)} aria-label={ver ? 'Ocultar contraseña' : 'Mostrar contraseña'}>{ver ? 'Ocultar' : 'Mostrar'}</button></div>
      {medidor && (
        <div className="meter" id={id + '-ayuda'}>
          <div className="bars4">{[1, 2, 3, 4].map((k) => <i key={k} className={n >= k ? `n${n}` : ''} />)}</div>
          <small>{value ? TXT[n] : 'Mínimo 8 caracteres, con letras y números. No uses tu DNI.'}</small>
        </div>
      )}
    </div>
  )
}
