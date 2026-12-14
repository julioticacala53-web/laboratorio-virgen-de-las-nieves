import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { HOME, useAuth } from '../auth.jsx'
import { Icon, Logo } from './Icon.jsx'
import Chat from './Chat.jsx'
import BotonInstalar from './InstalarApp.jsx'

export default function PublicLayout() {
  const [open, setOpen] = useState(false)
  const [scroll, setScroll] = useState(false)
  const { perfil, listo } = useAuth()
  const { pathname } = useLocation()
  const nav = useNavigate()
  // Quien ya tiene sesión y abre la página entra directo a su panel. Si después vuelve al inicio
  // con el logo (en la misma pestaña), se le deja ver la página pública.
  useEffect(() => {
    if (listo && perfil && pathname === '/' && !sessionStorage.getItem('lv-panel')) nav(HOME[perfil.rol], { replace: true })
  }, [listo, perfil, pathname, nav])
  useEffect(() => {
    const f = () => {
      setScroll(window.scrollY > 40)
      const h = document.documentElement.scrollHeight - window.innerHeight
      document.documentElement.style.setProperty('--avance', h > 0 ? (window.scrollY / h).toFixed(4) : 0)
    }
    f(); window.addEventListener('scroll', f, { passive: true })
    return () => window.removeEventListener('scroll', f)
  }, [])
  return (
    <div className="pub oscuro">
      <a href="#contenido" className="skip">Saltar al contenido</a>
      <div className="avance" aria-hidden="true" />
      <header className={`top ${scroll ? 'scrolled' : ''}`}><div className="wrap">
        <Link className="logo" to="/" aria-label="Inicio"><Logo /></Link>
        <nav className={`nav ${open ? 'open' : ''}`} onClick={() => setOpen(false)} aria-label="Menú principal">
          <NavLink to="/analisis">Análisis</NavLink>
          <Link to="/#proceso">Proceso</Link>
          <Link to="/#compromiso">Compromiso</Link>
          <NavLink to="/verificar">Verificar informe</NavLink>
          {!perfil && <NavLink to="/ingresar" className="only-m">Ingresar</NavLink>}
          {!perfil && <NavLink to="/registro" className="only-m">Crear cuenta</NavLink>}
          <BotonInstalar className="only-m nav-inst" texto="Instalar la app en mi celular" />
        </nav>
        <div className="acts">
          <BotonInstalar className="btn b-line inst-d" />
          {perfil
            ? <Link className="btn b-line" to={HOME[perfil.rol]}><Icon n="home" />Mi panel</Link>
            : <Link className="btn b-line" to="/ingresar">Ingresar</Link>}
          {pathname !== '/cita' && (!perfil || perfil.rol === 'PACIENTE') && <Link className="btn b-blue" to="/cita">Reservar</Link>}
        </div>
        <button className="burger" onClick={() => setOpen(!open)} aria-label="Abrir menú" aria-expanded={open}><Icon n={open ? 'x' : 'menu'} /></button>
      </div></header>
      <main id="contenido"><Outlet /></main>
      <Chat />
    </div>
  )
}

export function Footer() {
  return (
    <footer><div className="wrap">
      <div><Link className="logo" to="/"><Logo size={36} /></Link><p className="muted" style={{ marginTop: 18, maxWidth: '34em' }}>Laboratorio Clínico Virgen de las Nieves. Servicio Médico de Apoyo de Patología Clínica: análisis con doble validación profesional y resultados verificables por QR.</p></div>
      <div><h4>Pacientes</h4><Link to="/cita">Reservar cita</Link><Link to="/registro">Crear cuenta</Link><Link to="/ingresar">Mis resultados</Link><Link to="/analisis">Análisis y precios</Link></div>
      <div><h4>Profesionales</h4><Link to="/ingresar">Acceso médicos</Link><Link to="/ingresar">Acceso personal</Link><Link to="/verificar">Verificar un informe</Link></div>
      <div><h4>Contacto</h4><a href="tel:+5151321450">(051) 32 1450</a><span style={{ display: 'block', padding: '6px 0' }}>951 204 880</span><Link to="/#sede">Av. Circunvalación 245</Link><Link to="/privacidad">Protección de datos</Link></div>
    </div><div className="wrap legal"><span>© {new Date().getFullYear()} LabVirgen · Laboratorio Clínico Virgen de las Nieves</span><span>Ley N° 29733 · NTS 139-MINSA</span></div></footer>
  )
}
