import { Icon } from '../../components/Icon.jsx'

export function LadoFoto({ titulo, texto, img = '/img/lab.jpg' }) {
  return (
    <div className="pic" style={{ backgroundImage: `url(${img})` }}><div>
      <h2>{titulo}</h2>
      <p>{texto}</p>
      <div className="roles">
        <span><Icon n="user" />Pacientes: citas, pagos y resultados</span>
        <span><Icon n="users" />Médicos: casos asignados por el laboratorio</span>
        <span><Icon n="micro" />Personal: muestras, validación y pagos</span>
      </div>
    </div></div>
  )
}
