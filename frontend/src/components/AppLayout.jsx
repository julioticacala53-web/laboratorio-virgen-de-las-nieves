import { useEffect, useState } from 'react'
import { Link, Navigate, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import { ROLES, api } from '../api.js'
import { Icon, Logo } from './Icon.jsx'
import Chat from './Chat.jsx'
import BotonInstalar from './InstalarApp.jsx'

const STAFF = [['/personal', 'cal', 'Agenda'], ['/personal/laboratorio', 'micro', 'Laboratorio', 'lab'], ['/personal/pagos', 'wallet', 'Pagos', 'pagos'], ['/personal/pacientes', 'users', 'Pacientes']]
const NAV = {
  PACIENTE: [['/paciente', 'home', 'Inicio'], ['/paciente/reservar', 'cal', 'Reservar'], ['/cuenta', 'user', 'Mi cuenta']],
  MEDICO: [['/medico', 'users', 'Mis casos'], ['/cuenta', 'user', 'Mi cuenta']],
  PERSONAL: [...STAFF, ['/cuenta', 'user', 'Mi cuenta']],
  ADMIN: [...STAFF, ['/admin/usuarios', 'shield', 'Usuarios'], ['/admin/catalogo', 'flask', 'Catálogo'], ['/admin/auditoria', 'history', 'Auditoría'], ['/admin/ajustes', 'gear', 'Ajustes'], ['/cuenta', 'user', 'Mi cuenta']],
}

/** Panel privado: exige sesión y (opcional) uno de los roles indicados. */
export default function AppLayout({ roles }) {
  const { perfil, listo, logout } = useAuth()
  const nav = useNavigate()
  const { pathname } = useLocation()
  const [badges, setBadges] = useState({})
  const staff = perfil && ['PERSONAL', 'ADMIN'].includes(perfil.rol)

  useEffect(() => {
    if (!staff) return
    const cargar = () => api('/personal/resumen').then((r) => setBadges({ lab: r.porValidar, pagos: r.pagosPorConfirmar })).catch(() => {})
    cargar()
    const t = setInterval(cargar, 60000)
    return () => clearInterval(t)
  }, [staff, pathname])
  useEffect(() => { if (perfil) sessionStorage.setItem('lv-panel', '1') }, [perfil])

  if (!listo) return <div className="loading">Cargando…</div>
  if (!perfil) return <Navigate to={`/ingresar?next=${encodeURIComponent(pathname)}`} replace />
  if (roles && !roles.includes(perfil.rol)) return <Navigate to="/" replace />
  const iniciales = (perfil.nombres[0] + perfil.apellidos[0]).toUpperCase()
  const salir = async () => { await logout(); sessionStorage.removeItem('lv-panel'); nav('/') }
  const items = NAV[perfil.rol]
  const link = ([to, i, t, b]) => (
    <NavLink key={to} to={to} end={to === '/personal' || to === '/paciente'}>
      <Icon n={i} /><span>{t}</span>{b && badges[b] > 0 && <em className="badge" aria-label={`${badges[b]} pendientes`}>{badges[b]}</em>}
    </NavLink>
  )
  return (
    <div className="app">
      <a href="#contenido" className="skip">Saltar al contenido</a>
      <aside className="side oscuro" aria-label="Menú principal">
        <Link className="logo" to="/"><Logo size={38} small={ROLES[perfil.rol]} /></Link>
        {items.map(link)}
        <div className="me"><div className="av">{iniciales}</div><div><b>{perfil.nombre}</b><small>{perfil.email}</small></div></div>
        <div className="side-foot"><BotonInstalar className="" /><button onClick={salir}><Icon n="out" />Salir</button></div>
      </aside>
      <header className="mtop oscuro"><Link className="logo" to="/"><Logo size={34} small={ROLES[perfil.rol]} /></Link>
        <div className="mtop-r"><button className="av" onClick={salir} aria-label="Cerrar sesión" title="Cerrar sesión">{iniciales}</button></div></header>
      <main className="main" id="contenido"><Outlet /></main>
      <nav className="mtabs" aria-label="Menú">{items.map(link)}</nav>
      {perfil.rol === 'PACIENTE' && <Chat />}
    </div>
  )
}
