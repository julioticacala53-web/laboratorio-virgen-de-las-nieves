// Cliente HTTP de la API. Todas las peticiones van a /api, que Caddy envía al API Gateway (ms-gateway-server).
// La sesión viaja en una cookie HttpOnly (JavaScript no puede leerla). Para las peticiones que
// cambian datos se envía la cabecera X-XSRF-TOKEN con el valor de la cookie XSRF-TOKEN (protección CSRF).

const leerCookie = (n) => document.cookie.split('; ').find((c) => c.startsWith(n + '='))?.split('=')[1]

export async function api(path, { method = 'GET', body, form } = {}) {
  // Equivalente a los interceptors de la Guía 4: cada petición lleva un id único y el nombre del cliente
  // (el Gateway las deja pasar en su configuración CORS y responde con la cabecera X-Gateway).
  const headers = { Accept: 'application/json', 'X-Request-Id': crypto.randomUUID?.() ?? String(Date.now()), 'X-Client': 'portal-web' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (method !== 'GET') {
    let xsrf = leerCookie('XSRF-TOKEN')
    if (!xsrf) { await fetch('/api/auth/me', { credentials: 'same-origin' }); xsrf = leerCookie('XSRF-TOKEN') }
    if (xsrf) headers['X-XSRF-TOKEN'] = decodeURIComponent(xsrf)
  }
  let res
  try {
    res = await fetch(`/api${path}`, { method, headers, credentials: 'same-origin', body: form ?? (body === undefined ? undefined : JSON.stringify(body)) })
  } catch {
    throw Object.assign(new Error('No hay conexión con el servidor. Revisa tu internet e inténtalo de nuevo.'), { status: 0 })
  }
  if (res.status === 401 && !path.startsWith('/auth/')) window.dispatchEvent(new Event('vn:logout'))
  const data = res.status === 204 ? null : await res.json().catch(() => null)
  if (!res.ok) {
    const msg = data?.detail || (res.status === 403 ? 'No tienes permiso para esta acción' : res.status === 401 ? 'Tu sesión terminó, vuelve a ingresar' : 'No se pudo completar la operación')
    throw Object.assign(new Error(msg), { status: res.status })
  }
  return data
}

// ---------- Formatos ----------
export const soles = (n) => `S/ ${Number(n).toFixed(Number(n) % 1 ? 2 : 0)}`
const DIAS = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb']
const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'set', 'oct', 'nov', 'dic']
export const fecha = (iso) => { const d = new Date(iso); return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}` }
export const hora = (iso) => new Date(iso).toLocaleTimeString('es-PE', { hour: 'numeric', minute: '2-digit' })
export const fechaHora = (iso) => `${fecha(iso)} ${hora(iso)}`
export const diaCorto = (d) => ({ dia: DIAS[d.getDay()], num: d.getDate(), mes: MESES[d.getMonth()] })
export const fechaLarga = (iso) => new Date(iso).toLocaleDateString('es-PE', { weekday: 'long', day: 'numeric', month: 'long' })
export const isoLocal = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
export const hace = (iso) => {
  const m = Math.round((Date.now() - new Date(iso).getTime()) / 60000)
  if (m < 1) return 'hace un momento'
  if (m < 60) return `hace ${m} min`
  if (m < 1440) return `hace ${Math.round(m / 60)} h`
  return fechaHora(iso)
}

// Estado de la cita/muestra: [texto, clase de color]
export const ESTADOS = {
  PENDIENTE: ['Reservada', 'wait'],
  RECIBIDA: ['Muestra recibida', 'new'],
  EN_ANALISIS: ['En análisis', 'new'],
  EN_VALIDACION: ['En validación', 'new'],
  PUBLICADA: ['Resultado listo', 'ok'],
  CANCELADA: ['Cancelada', 'bad'],
}
export const FLUJO = ['PENDIENTE', 'RECIBIDA', 'EN_ANALISIS', 'EN_VALIDACION', 'PUBLICADA']

export const PAGOS = {
  PENDIENTE: ['Pago pendiente', 'wait'],
  POR_CONFIRMAR: ['Pago en revisión', 'new'],
  CONFIRMADO: ['Pagado', 'ok'],
  RECHAZADO: ['Pago observado', 'bad'],
}

export const ROLES = { PACIENTE: 'Paciente', MEDICO: 'Médico', PERSONAL: 'Personal', ADMIN: 'Administrador' }
