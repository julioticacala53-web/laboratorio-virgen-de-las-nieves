import { useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import { HOME, useAuth } from '../auth.jsx'
import { Icon, Logo } from './Icon.jsx'
import Chat from './Chat.jsx'
import TamanoTexto from './TamanoTexto.jsx'

export default function PublicLayout() {
  const [open, setOpen] = useState(false)
  const { perfil } = useAuth()
  const { pathname } = useLocation()
  const close = () => setOpen(false)
  return (
    <>
      <a href="#contenido" className="skip">Saltar al contenido</a>
      <header className="top"><div className="wrap">
        <Link className="logo" to="/"><Logo /></Link>
        <nav className={`nav ${open ? 'open' : ''}`} onClick={close} aria-label="Menú principal">
          <NavLink to="/" end>Inicio</NavLink>
          <NavLink to="/analisis">Análisis y precios</NavLink>
          <Link to="/#como">Cómo funciona</Link>
          <Link to="/#sede">Sede y horarios</Link>
          <NavLink to="/verificar">Verificar informe</NavLink>
          {!perfil && <NavLink to="/registro" className="only-m">Crear cuenta</NavLink>}
        </nav>
        <div className="acts">
          <TamanoTexto />
          {perfil
            ? <Link className="btn b-line" to={HOME[perfil.rol]}><Icon n="user" />Mi cuenta</Link>
            : <Link className="btn b-line" to="/ingresar"><Icon n="user" />Ingresar</Link>}
          {pathname !== '/cita' && (!perfil || perfil.rol === 'PACIENTE') && <Link className="btn b-red" to="/cita">Reservar cita</Link>}
        </div>
        <button className="burger" onClick={() => setOpen(!open)} aria-label="Abrir menú" aria-expanded={open}><Icon n="menu" /></button>
      </div></header>
      <main id="contenido"><Outlet /></main>
      <Chat />
    </>
  )
}

export function Footer() {
  return (
    <footer><div className="wrap">
      <div><Link className="logo" to="/"><Logo /></Link><p style={{ marginTop: 14, maxWidth: '26em' }}>Servicio Médico de Apoyo de Patología Clínica. Resultados validados por profesionales y disponibles en línea.</p></div>
      <div><h4>Pacientes</h4><Link to="/cita">Reservar cita</Link><Link to="/registro">Crear cuenta</Link><Link to="/ingresar">Mis resultados</Link><Link to="/analisis">Análisis y precios</Link></div>
      <div><h4>Profesionales</h4><Link to="/ingresar">Acceso médicos</Link><Link to="/ingresar">Acceso personal</Link><Link to="/verificar">Verificar un informe</Link></div>
      <div><h4>Contacto</h4><Link to="/#sede">Av. Circunvalación 245</Link><a href="tel:+5151321450">(051) 32 1450</a><Link to="/privacidad">Protección de datos</Link></div>
    </div><div className="wrap legal">© {new Date().getFullYear()} Laboratorio Clínico Virgen de las Nieves · Tus datos se tratan conforme a la Ley N° 29733.</div></footer>
  )
}
