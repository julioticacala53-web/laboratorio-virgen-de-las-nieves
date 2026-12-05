import { createContext, useCallback, useContext, useRef, useState } from 'react'
import { Icon } from './Icon.jsx'

const Ctx = createContext(() => {})
export const useToast = () => useContext(Ctx)

export function ToastProvider({ children }) {
  const [msg, setMsg] = useState('')
  const [on, setOn] = useState(false)
  const t = useRef()
  const show = useCallback((m) => {
    setMsg(m); setOn(true)
    clearTimeout(t.current)
    t.current = setTimeout(() => setOn(false), 2600)
  }, [])
  return (
    <Ctx.Provider value={show}>
      {children}
      <div className={`toast ${on ? 'on' : ''}`} role="status"><Icon n="check" /><span>{msg}</span></div>
    </Ctx.Provider>
  )
}
