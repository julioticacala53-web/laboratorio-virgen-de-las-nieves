import { useEffect } from 'react'
import { Link, Route, Routes, useLocation } from 'react-router-dom'
import { Sprite } from './components/Icon.jsx'
import PublicLayout from './components/PublicLayout.jsx'
import AppLayout from './components/AppLayout.jsx'
import Inicio from './pages/Inicio.jsx'
import Analisis from './pages/Analisis.jsx'
import Cita, { CitaPublica } from './pages/Cita.jsx'
import Ingresar from './pages/auth/Ingresar.jsx'
import Registro from './pages/auth/Registro.jsx'
import Confirmar from './pages/auth/Confirmar.jsx'
import Recuperar from './pages/auth/Recuperar.jsx'
import CrearClave from './pages/auth/CrearClave.jsx'
import Privacidad from './pages/Privacidad.jsx'
import VerificarInforme from './pages/VerificarInforme.jsx'
import Paciente from './pages/Paciente.jsx'
import Informe from './pages/Informe.jsx'
import Medico from './pages/Medico.jsx'
import Cuenta from './pages/Cuenta.jsx'
import Agenda from './pages/personal/Agenda.jsx'
import Laboratorio from './pages/personal/Laboratorio.jsx'
import Pagos from './pages/personal/Pagos.jsx'
import Pacientes from './pages/personal/Pacientes.jsx'
import Usuarios from './pages/admin/Usuarios.jsx'
import Catalogo from './pages/admin/Catalogo.jsx'
import Auditoria from './pages/admin/Auditoria.jsx'
import Ajustes from './pages/admin/Ajustes.jsx'

const TITULOS = { '/': 'Inicio', '/analisis': 'Análisis y precios', '/cita': 'Reservar cita', '/ingresar': 'Ingresar', '/registro': 'Crear cuenta', '/recuperar': 'Recuperar contraseña',
  '/paciente': 'Mi panel', '/paciente/reservar': 'Reservar cita', '/medico': 'Mis casos', '/personal': 'Agenda', '/personal/laboratorio': 'Laboratorio', '/personal/pagos': 'Pagos',
  '/personal/pacientes': 'Pacientes', '/admin/usuarios': 'Usuarios', '/admin/catalogo': 'Catálogo', '/admin/auditoria': 'Auditoría', '/admin/ajustes': 'Ajustes', '/cuenta': 'Mi cuenta', '/privacidad': 'Protección de datos' }

function ScrollTop() {
  const { pathname, hash } = useLocation()
  useEffect(() => {
    document.title = `${TITULOS[pathname] || (pathname.startsWith('/verificar') ? 'Verificar informe' : pathname.startsWith('/resultados') ? 'Informe de resultados' : 'Laboratorio')} · Virgen de las Nieves`
    if (hash) requestAnimationFrame(() => document.getElementById(hash.slice(1))?.scrollIntoView())
    else window.scrollTo(0, 0)
  }, [pathname, hash])
  return null
}

const STAFF = ['PERSONAL', 'ADMIN']

export default function App() {
  return (
    <>
      <Sprite />
      <ScrollTop />
      <Routes>
        <Route element={<PublicLayout />}>
          <Route path="/" element={<Inicio />} />
          <Route path="/analisis" element={<Analisis />} />
          <Route path="/cita" element={<CitaPublica />} />
          <Route path="/ingresar" element={<Ingresar />} />
          <Route path="/registro" element={<Registro />} />
          <Route path="/confirmar" element={<Confirmar />} />
          <Route path="/recuperar" element={<Recuperar />} />
          <Route path="/restablecer" element={<CrearClave />} />
          <Route path="/activar" element={<CrearClave invitacion />} />
          <Route path="/verificar" element={<VerificarInforme />} />
          <Route path="/verificar/:codigo" element={<VerificarInforme />} />
          <Route path="/privacidad" element={<Privacidad />} />
          <Route path="*" element={<div className="wrap narrow"><div className="card pad done"><h1 className="h2">Página no encontrada</h1><p className="muted" style={{ margin: '10px 0 20px' }}>El enlace no existe o cambió.</p><Link className="btn b-blue" to="/">Ir al inicio</Link></div></div>} />
        </Route>
        <Route element={<AppLayout roles={['PACIENTE']} />}>
          <Route path="/paciente" element={<Paciente />} />
          <Route path="/paciente/reservar" element={<Cita />} />
        </Route>
        <Route element={<AppLayout roles={['MEDICO']} />}>
          <Route path="/medico" element={<Medico />} />
        </Route>
        <Route element={<AppLayout roles={STAFF} />}>
          <Route path="/personal" element={<Agenda />} />
          <Route path="/personal/laboratorio" element={<Laboratorio />} />
          <Route path="/personal/pagos" element={<Pagos />} />
          <Route path="/personal/pacientes" element={<Pacientes />} />
        </Route>
        <Route element={<AppLayout roles={['ADMIN']} />}>
          <Route path="/admin/usuarios" element={<Usuarios />} />
          <Route path="/admin/catalogo" element={<Catalogo />} />
          <Route path="/admin/auditoria" element={<Auditoria />} />
          <Route path="/admin/ajustes" element={<Ajustes />} />
        </Route>
        <Route element={<AppLayout />}>
          <Route path="/cuenta" element={<Cuenta />} />
          <Route path="/resultados/:citaId" element={<Informe />} />
        </Route>
      </Routes>
    </>
  )
}
