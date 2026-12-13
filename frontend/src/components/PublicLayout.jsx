import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import { HOME, useAuth } from '../auth.jsx'
import { Icon, Logo } from './Icon.jsx'
import Chat from './Chat.jsx'
import TamanoTexto from './TamanoTexto.jsx'

export default function PublicLayout() {
  const [open, setOpen] = useState(false)
  const [scroll, setScroll] = useState(false)
  const { perfil } = useAuth()
  const { pathname } = useLocation()
  useEffect(() => {
    const f = () => setScroll(window.scrollY > 8)
    f(); window.addEventListener('scroll', f, { passive: true })
    return () => window.removeEventListener('scroll', f)
  }, [])
  return (
    <>
      <a href="#contenido" className="skip">Saltar al contenido</a>
      <div className="infobar"><div className="wrap">
        <div><span className="hor"><Icon n="clock" />Lun–Vie 07:00–19:00 · Sáb 07:00–13:00</span><span className="dir"><Icon n="pin" />Av. Circunvalación 245</span></div>
        <div><a href="tel:+5151321450"><Icon n="phone" />(051) 32 1450</a><Link to="/verificar"><Icon n="qr" />Verificar informe</Link></div>
      </div></div>
      <header className={`top ${scroll ? 'scrolled' : ''}`}><div className="wrap">
        <Link className="logo" to="/" aria-label="Inicio"><Logo /></Link>
        <nav className={`nav ${open ? 'open' : ''}`} onClick={() => setOpen(false)} aria-label="Menú principal">
          <NavLink to="/analisis">Análisis y precios</NavLink>
          <Link to="/#como">Cómo funciona</Link>
          <Link to="/#sede">Sede</Link>
          <NavLink to="/verificar">Verificar informe</NavLink>
          {!perfil && <NavLink to="/ingresar" className="only-m">Ingresar</NavLink>}
          {!perfil && <NavLink to="/registro" className="only-m">Crear cuenta</NavLink>}
        </nav>
        <div className="acts">
          <TamanoTexto />
          {perfil
            ? <Link className="btn b-line" to={HOME[perfil.rol]}>Mi cuenta</Link>
            : <Link className="btn b-line" to="/ingresar">Ingresar</Link>}
          {pathname !== '/cita' && (!perfil || perfil.rol === 'PACIENTE') && <Link className="btn b-blue" to="/cita">Reservar</Link>}
        </div>
        <button className="burger" onClick={() => setOpen(!open)} aria-label="Abrir menú" aria-expanded={open}><Icon n={open ? 'x' : 'menu'} /></button>
      </div></header>
      <main id="contenido"><Outlet /></main>
      <Chat />
    </>
  )
}

export function Footer() {
  return (
    <footer><div className="wrap">
      <div><Link className="logo" to="/"><Logo /></Link><p className="muted" style={{ marginTop: 18, maxWidth: '24em' }}>Servicio Médico de Apoyo de Patología Clínica. Resultados validados dos veces y disponibles en línea.</p></div>
      <div><h4>Pacientes</h4><Link to="/cita">Reservar cita</Link><Link to="/registro">Crear cuenta</Link><Link to="/ingresar">Mis resultados</Link><Link to="/analisis">Análisis y precios</Link></div>
      <div><h4>Profesionales</h4><Link to="/ingresar">Acceso médicos</Link><Link to="/ingresar">Acceso personal</Link><Link to="/verificar">Verificar un informe</Link></div>
      <div><h4>Contacto</h4><Link to="/#sede">Av. Circunvalación 245</Link><a href="tel:+5151321450" className="mono">(051) 32 1450</a><Link to="/privacidad">Protección de datos</Link></div>
    </div><div className="wrap legal"><span>© {new Date().getFullYear()} Laboratorio Clínico Virgen de las Nieves</span><span className="mono">Ley N° 29733 · NTS 139-MINSA</span></div></footer>
  )
}
