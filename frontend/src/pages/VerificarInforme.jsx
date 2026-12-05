import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { api, fecha, fechaHora } from '../api.js'
import { Icon } from '../components/Icon.jsx'
import { Footer } from '../components/PublicLayout.jsx'

/** Verificación pública de autenticidad de un informe (QR del PDF). No muestra valores clínicos. */
export default function VerificarInforme() {
  const { codigo } = useParams()
  const nav = useNavigate()
  const [c, setC] = useState(codigo || '')
  const [r, setR] = useState(null)
  useEffect(() => { setR(null); if (codigo) api(`/verificar/${encodeURIComponent(codigo)}`).then(setR).catch(() => setR({ valido: false })) }, [codigo])
  return (
    <>
      <div className="wrap narrow" style={{ paddingBottom: 60 }}>
        <div className="card pad">
          <div className="ico b" style={{ marginBottom: 14 }}><Icon n="qr" /></div>
          <h1 className="h2">Verificar un informe</h1>
          <p className="muted" style={{ margin: '8px 0 18px' }}>Escribe el código de verificación impreso en el PDF (o escanea su QR) para comprobar que fue emitido por el laboratorio.</p>
          <form onSubmit={(e) => { e.preventDefault(); c.trim() && nav(`/verificar/${c.trim().toUpperCase()}`) }} className="inline-f">
            <input className="in mono" value={c} onChange={(e) => setC(e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 10))} placeholder="Ej. K7MXQ3TCPA" aria-label="Código de verificación" />
            <button className="btn b-blue">Verificar</button></form>
          {codigo && !r && <p className="loading">Verificando…</p>}
          {r?.valido && <div className="verif ok"><Icon n="shield" /><div><b>Informe auténtico</b>
            <dl><div><dt>Orden</dt><dd>{r.codigo}</dd></div><div><dt>Paciente</dt><dd>{r.paciente}</dd></div><div><dt>Análisis</dt><dd>{r.analisis}</dd></div>
              <div><dt>Fecha de toma</dt><dd>{fecha(r.fechaToma + 'T12:00')}</dd></div><div><dt>Validado</dt><dd>{fechaHora(r.validadoEn)} por {r.validadoPor}</dd></div></dl>
            <small>Por privacidad no mostramos los valores. Compara estos datos con el documento que tienes.</small></div></div>}
          {r && !r.valido && <div className="verif bad"><Icon n="x" /><div><b>No encontramos un informe con ese código</b><small>Revisa que esté bien escrito. Si persiste, el documento podría no ser auténtico: llámanos al (051) 32 1450.</small></div></div>}
        </div>
      </div>
      <Footer />
    </>
  )
}
