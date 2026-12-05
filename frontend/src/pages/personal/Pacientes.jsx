import { useEffect, useState } from 'react'
import { ESTADOS, api, fecha } from '../../api.js'
import { Icon } from '../../components/Icon.jsx'
import Modal from '../../components/Modal.jsx'
import { FichaCita } from './CitaStaff.jsx'

const edad = (n) => n ? Math.floor((Date.now() - new Date(n).getTime()) / 31557600000) : '—'

export default function Pacientes() {
  const [q, setQ] = useState('')
  const [lista, setLista] = useState(null)
  const [sel, setSel] = useState(null)
  const [citas, setCitas] = useState(null)
  const [ficha, setFicha] = useState(null)
  useEffect(() => { const t = setTimeout(() => api(`/personal/pacientes?q=${encodeURIComponent(q)}`).then(setLista).catch(() => setLista([])), 250); return () => clearTimeout(t) }, [q])
  const abrir = (p) => { setSel(p); setCitas(null); api(`/personal/pacientes/${p.id}`).then(setCitas).catch(() => setCitas([])) }
  return (
    <>
      <div className="mh"><div><h1 className="h2">Pacientes</h1><p>Busca por nombre, DNI o correo para ver su historial.</p></div>
        <form className="find" style={{ boxShadow: 'none', minWidth: 300 }} onSubmit={(e) => e.preventDefault()}>
          <label><Icon n="search" /><input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Nombre, DNI o correo" aria-label="Buscar paciente" autoFocus /></label></form></div>
      <div className="card tcard"><div className="tscroll"><table><thead><tr><th>Paciente</th><th className="hide-s">Contacto</th><th className="hide-s">Edad</th><th>Citas</th><th className="hide-s">Cuenta</th></tr></thead>
        <tbody>
          {!lista && <tr><td colSpan={5} className="loading">Cargando…</td></tr>}
          {lista?.length === 0 && <tr><td colSpan={5} className="loading">Sin coincidencias.</td></tr>}
          {lista?.map((p) => (
            <tr key={p.id} className="clic" onClick={() => abrir(p)}><td><b>{p.nombre}</b><div className="muted sm">DNI {p.dni}</div></td>
              <td className="hide-s sm">{p.email}<div className="muted">{p.celular}</div></td><td className="hide-s">{edad(p.fechaNacimiento)}</td><td>{p.citas}</td>
              <td className="hide-s">{!p.activo ? <span className="st bad">Inactiva</span> : p.verificado ? <span className="st ok">Verificada</span> : <span className="st wait">Sin confirmar</span>}</td></tr>))}
        </tbody></table></div></div>
      {sel && <Modal titulo={sel.nombre} onClose={() => setSel(null)} ancho={680}>
        <p className="muted sm">DNI {sel.dni} · {edad(sel.fechaNacimiento)} años · {sel.sexo === 'F' ? 'Femenino' : 'Masculino'} · {sel.email} · {sel.celular}</p>
        <div className="tscroll" style={{ marginTop: 14 }}><table><thead><tr><th>Orden</th><th>Análisis</th><th>Fecha</th><th>Estado</th></tr></thead>
          <tbody>{!citas && <tr><td colSpan={4} className="loading">Cargando…</td></tr>}
            {citas?.map((c) => <tr key={c.id} className="clic" onClick={() => setFicha(c.id)}><td><b>{c.codigo}</b></td><td className="sm">{c.analisis.map((a) => a.nombre).join(', ')}</td><td>{fecha(c.fechaHora)}</td><td><span className={`st ${ESTADOS[c.estado][1]}`}>{ESTADOS[c.estado][0]}</span></td></tr>)}</tbody></table></div>
      </Modal>}
      {ficha && <FichaCita id={ficha} onClose={() => setFicha(null)} />}
    </>
  )
}
