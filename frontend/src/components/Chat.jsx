import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import { Icon, Marca } from './Icon.jsx'

const INICIO = { de: 'bot', texto: '¡Hola! Soy el asistente del laboratorio. Te ayudo con horarios, precios, preparación, pagos y trámites.', sugerencias: ['¿Cuál es el horario?', '¿Cuánto cuesta el hemograma?', '¿Necesito ayuno para la glucosa?', '¿Cómo pago con Yape?'] }

/** RF-08 · Chat de consulta rápida (orientación administrativa, sin diagnósticos). */
export default function Chat() {
  const [abierto, setAbierto] = useState(false)
  const [msgs, setMsgs] = useState(() => JSON.parse(sessionStorage.getItem('vn_chat') || 'null') || [INICIO])
  const [txt, setTxt] = useState('')
  const [pensando, setPensando] = useState(false)
  const fin = useRef(null)
  const nav = useNavigate()
  useEffect(() => { sessionStorage.setItem('vn_chat', JSON.stringify(msgs.slice(-30))); fin.current?.scrollIntoView({ block: 'end' }) }, [msgs, abierto])

  const enviar = async (m) => {
    const t = (m ?? txt).trim()
    if (!t || pensando) return
    setTxt('')
    setMsgs((x) => [...x, { de: 'yo', texto: t }])
    setPensando(true)
    try {
      const r = await api('/chat', { method: 'POST', body: { mensaje: t.slice(0, 300) } })
      setMsgs((x) => [...x, { de: 'bot', texto: r.respuesta, sugerencias: r.sugerencias, enlaces: r.enlaces }])
    } catch (e) {
      setMsgs((x) => [...x, { de: 'bot', texto: e.status === 429 ? 'Estás escribiendo muy rápido, espera un momento.' : 'No pude responder ahora. Llámanos al (051) 32 1450.' }])
    } finally { setPensando(false) }
  }
  const ultimo = msgs[msgs.length - 1]

  return (
    <>
      <button className={`chat-fab ${abierto ? 'off' : ''}`} onClick={() => setAbierto(true)} aria-label="Abrir chat de ayuda"><Icon n="chat" /><span>¿Dudas?</span></button>
      {abierto && (
        <section className="chat" role="dialog" aria-label="Chat de consulta rápida">
          <header><div className="who"><span className="ava"><Marca size={26} marcas={false} /></span><div><b>Asistente del laboratorio</b><small><i />En línea · horarios, precios y preparación</small></div></div>
            <button onClick={() => setAbierto(false)} aria-label="Cerrar chat"><Icon n="x" /></button></header>
          <div className="chat-body" aria-live="polite">
            {msgs.map((m, i) => (
              <div key={i} className={`bub ${m.de}`}>
                <p>{m.texto}</p>
                {m.enlaces?.length > 0 && <div className="bub-links">{m.enlaces.map((e) => <button key={e.ruta} onClick={() => { setAbierto(false); nav(e.ruta) }}>{e.texto} →</button>)}</div>}
              </div>
            ))}
            {pensando && <div className="bub bot"><p className="dots"><i /><i /><i /></p></div>}
            <div ref={fin} />
          </div>
          {ultimo.de === 'bot' && ultimo.sugerencias?.length > 0 && !pensando &&
            <div className="chat-sug">{ultimo.sugerencias.map((s) => <button key={s} className="chip" onClick={() => enviar(s)}>{s}</button>)}</div>}
          <form onSubmit={(e) => { e.preventDefault(); enviar() }}>
            <input className="in" value={txt} onChange={(e) => setTxt(e.target.value)} placeholder="Escribe tu pregunta…" maxLength={300} aria-label="Tu pregunta" />
            <button className="btn b-blue" disabled={!txt.trim() || pensando} aria-label="Enviar"><Icon n="send" /></button>
          </form>
        </section>
      )}
    </>
  )
}
