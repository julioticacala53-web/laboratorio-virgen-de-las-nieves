/** Métodos de pago del laboratorio: nombres, disponibilidad y su distintivo. */

export const METODOS = {
  YAPE: { nombre: 'Yape', corto: 'Yape', detalle: 'Desde tu celular, escaneando el QR o al número' },
  PLIN: { nombre: 'Plin', corto: 'Plin', detalle: 'Desde la app de tu banco (BBVA, Interbank, Scotiabank…)' },
  TRANSFERENCIA: { nombre: 'Transferencia bancaria', corto: 'Transferencia', detalle: 'A nuestra cuenta, desde cualquier banco' },
  SEDE: { nombre: 'En la sede', corto: 'En sede', detalle: 'Efectivo antes de la toma de muestra' },
}

export const EN_LINEA = ['YAPE', 'PLIN', 'TRANSFERENCIA']

export const BANCOS = ['BCP', 'Interbank', 'BBVA', 'Scotiabank', 'Banco de la Nación', 'BanBif', 'Banco Pichincha',
  'Caja Arequipa', 'Caja Cusco', 'Caja Huancayo', 'Caja Piura', 'Otro']

/** ¿El administrador configuró este método? (SEDE siempre está). */
export const disponible = (info, m) => m === 'SEDE'
  || (m === 'YAPE' && !!info?.yapeNumero)
  || (m === 'PLIN' && !!info?.plinNumero)
  || (m === 'TRANSFERENCIA' && !!info?.transferencia?.cuenta)

export const enLineaDisponibles = (info) => EN_LINEA.filter((m) => disponible(info, m))

/** "Yape · op. 0123456", "Transferencia BCP · op. …", "En sede". */
export const etiquetaPago = (p) => {
  if (!p) return ''
  const base = METODOS[p.metodo]?.corto || p.metodo
  return `${base}${p.bancoOrigen ? ` desde ${p.bancoOrigen}` : ''}${p.operacion ? ` · op. ${p.operacion}` : ''}`
}

/** Distintivo pequeño del método (colores de cada app). */
export function Marca({ m, grande = false }) {
  const cls = `mp mp-${(m || '').toLowerCase()}${grande ? ' mp-g' : ''}`
  if (m === 'YAPE') return <span className={cls}>yape</span>
  if (m === 'PLIN') return <span className={cls}>plin</span>
  if (m === 'TRANSFERENCIA') return <span className={cls} aria-label="Transferencia"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10 12 4l9 6M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18" /></svg></span>
  return <span className={cls} aria-label="Sede"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="18" height="12" rx="2" /><circle cx="12" cy="12" r="2.5" /></svg></span>
}
