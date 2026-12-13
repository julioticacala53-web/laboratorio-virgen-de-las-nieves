import { Icon } from '../../components/Icon.jsx'
import Topo from '../../components/Topo.jsx'

export function LadoFoto({ titulo, texto }) {
  return (
    <div className="pic"><Topo semilla={3} lineas={18} /><div>
      <span className="eyebrow" style={{ color: '#A9BCCD' }}>Un solo acceso</span>
      <h2 style={{ marginTop: 18 }}>{titulo}</h2>
      <p>{texto}</p>
      <div className="roles">
        <span><Icon n="user" />Pacientes — citas, pagos y resultados</span>
        <span><Icon n="users" />Médicos — los casos que el laboratorio les asigna</span>
        <span><Icon n="micro" />Personal — muestras, validación y pagos</span>
      </div>
    </div></div>
  )
}
