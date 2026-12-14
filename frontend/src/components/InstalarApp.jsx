import { useEffect, useState } from 'react'
import { Icon } from './Icon.jsx'
import Modal from './Modal.jsx'

// El navegador avisa una sola vez que la página se puede instalar (Android, Chrome y Edge en computadora).
// Se guarda ese aviso para mostrar nuestro propio botón «Instalar app» cuando la persona quiera.
let aviso = null
const avisar = new Set()
if (typeof window !== 'undefined') {
  window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); aviso = e; avisar.forEach((f) => f()) })
  window.addEventListener('appinstalled', () => { aviso = null; avisar.forEach((f) => f()) })
}

const esIos = () => /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
const instalada = () => window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true

export function useInstalar() {
  const [, refrescar] = useState(0)
  useEffect(() => {
    const f = () => refrescar((x) => x + 1)
    avisar.add(f)
    return () => avisar.delete(f)
  }, [])
  const ios = esIos()  // Safari en iPhone no avisa: se explica cómo instalar a mano
  return {
    puede: !instalada() && (ios || !!aviso),
    ios,
    async instalar() {
      if (!aviso) return
      aviso.prompt()
      await aviso.userChoice.catch(() => {})
      aviso = null
      avisar.forEach((f) => f())
    },
  }
}

/** Botón «Instalar app». En iPhone (Safari no permite instalar con un botón) explica los pasos. */
export default function BotonInstalar({ className = 'btn b-line', texto = 'Instalar app' }) {
  const { puede, ios, instalar } = useInstalar()
  const [pasos, setPasos] = useState(false)
  if (!puede) return null
  return (
    <>
      <button type="button" className={`inst-app ${className}`} onClick={(e) => { e.stopPropagation(); ios ? setPasos(true) : instalar() }}>
        <Icon n="dl" />{texto}
      </button>
      {pasos && (
        <Modal titulo="Instalar LabVirgen en tu iPhone" onClose={() => setPasos(false)} ancho={420}>
          <ol className="pasos">
            <li>Abre esta página en <b>Safari</b>.</li>
            <li>Toca el botón <b>Compartir</b> <Icon n="upl" /> en la barra de abajo.</li>
            <li>Elige <b>«Agregar a inicio»</b> y luego <b>Agregar</b>.</li>
            <li>Aparecerá el ícono de <b>LabVirgen</b> en tu pantalla de inicio. Ábrelo desde ahí.</li>
          </ol>
          <div className="modal-acts"><button className="btn b-red" onClick={() => setPasos(false)}>Entendido</button></div>
        </Modal>
      )}
    </>
  )
}
