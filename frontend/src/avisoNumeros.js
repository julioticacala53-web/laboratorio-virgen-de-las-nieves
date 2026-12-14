/**
 * Los campos numéricos (DNI, celular, CMP, CCI…) descartan letras y símbolos. Para que no parezca que
 * "no dejan escribir", al teclear un carácter no permitido se muestra un aviso pequeño bajo el campo.
 * Aplica a inputs con inputMode numeric/tel; data-solo cambia los caracteres permitidos (ej. "0-9-").
 */
let aviso = null
let timer = null

function mostrar(input) {
  const r = input.getBoundingClientRect()
  if (!aviso) {
    aviso = document.createElement('div')
    aviso.className = 'aviso-num'
    aviso.setAttribute('role', 'status')
    document.body.appendChild(aviso)
  }
  aviso.textContent = input.dataset.aviso || 'Este campo solo acepta números'
  aviso.style.left = `${Math.max(8, r.left)}px`
  aviso.style.top = `${r.bottom + 6}px`
  aviso.classList.add('ver')
  clearTimeout(timer)
  timer = setTimeout(() => aviso.classList.remove('ver'), 1800)
}

export function activarAvisoNumeros() {
  document.addEventListener('beforeinput', (e) => {
    const el = e.target
    if (!(el instanceof HTMLInputElement) || !e.data) return
    const modo = el.getAttribute('inputmode')
    if (!el.dataset.solo && modo !== 'numeric' && modo !== 'tel') return
    const permitido = new RegExp(`^[${el.dataset.solo || '0-9'}]*$`)
    if (!permitido.test(e.data)) mostrar(el)
  }, true)
  const ocultar = () => aviso?.classList.remove('ver')
  window.addEventListener('scroll', ocultar, true)
}
