import { useEffect, useState } from 'react'
import { api } from './api.js'

let cache = null

/** Catálogo público de análisis (se pide una sola vez por visita). */
export function useAnalisis() {
  const [lista, setLista] = useState(cache)
  const [error, setError] = useState('')
  useEffect(() => {
    if (cache) return
    api('/analisis').then((l) => { cache = l; setLista(l) }).catch((e) => setError(e.message))
  }, [])
  return { lista, error }
}

let info = null
/** Datos públicos del laboratorio (Yape). */
export function useInfo() {
  const [d, setD] = useState(info)
  useEffect(() => { if (!info) api('/info').then((x) => { info = x; setD(x) }).catch(() => setD({})) }, [])
  return d
}
export const olvidarInfo = () => { info = null }
