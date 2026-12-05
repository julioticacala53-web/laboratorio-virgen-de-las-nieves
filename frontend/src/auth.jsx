import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api } from './api.js'

const AuthCtx = createContext(null)
export const useAuth = () => useContext(AuthCtx)

// Pantalla de inicio de cada rol después del ingreso
export const HOME = { PACIENTE: '/paciente', MEDICO: '/medico', PERSONAL: '/personal', ADMIN: '/personal' }

export function AuthProvider({ children }) {
  const [perfil, setPerfil] = useState(null)
  const [listo, setListo] = useState(false)

  useEffect(() => {
    api('/auth/me').then((p) => setPerfil(p || null)).catch(() => setPerfil(null)).finally(() => setListo(true))
    const out = () => setPerfil(null)
    window.addEventListener('vn:logout', out)
    return () => window.removeEventListener('vn:logout', out)
  }, [])

  const login = async (email, password) => {
    const p = await api('/auth/login', { method: 'POST', body: { email, password } })
    setPerfil(p)
    return p
  }
  const logout = useCallback(async () => {
    try { await api('/auth/logout', { method: 'POST' }) } catch { /* la cookie igual vence */ }
    setPerfil(null)
  }, [])

  return <AuthCtx.Provider value={{ perfil, setPerfil, listo, login, logout }}>{children}</AuthCtx.Provider>
}
