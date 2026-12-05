import { ESTADOS, FLUJO, fechaHora } from '../api.js'
import { Icon } from './Icon.jsx'

/** Línea de tiempo de la muestra (trazabilidad RF-04) a partir de los eventos registrados. */
export default function Seguimiento({ cita, detalle = true }) {
  const ev = cita.eventos || []
  if (cita.estado === 'CANCELADA') {
    const c = ev.find((e) => e.estado === 'CANCELADA')
    return <div className="err" style={{ display: 'block' }}>Cita cancelada{c ? ` el ${fechaHora(c.fecha)} · ${c.nota || ''}` : ''}</div>
  }
  const actual = FLUJO.indexOf(cita.estado)
  return (
    <ol className="track">
      {FLUJO.map((s, i) => {
        const e = [...ev].reverse().find((x) => x.estado === s)
        const st = i < actual ? 'hecho' : i === actual ? 'ahora' : ''
        return (
          <li key={s} className={st}>
            <span className="dot">{i < actual || (i === actual && s === 'PUBLICADA') ? <Icon n="check" /> : i + 1}</span>
            <div><b>{ESTADOS[s][0]}</b>
              {e && detalle && <small>{fechaHora(e.fecha)} · {e.usuario}{e.nota ? ` · ${e.nota}` : ''}</small>}
              {e && !detalle && <small>{fechaHora(e.fecha)}</small>}
            </div>
          </li>
        )
      })}
    </ol>
  )
}
