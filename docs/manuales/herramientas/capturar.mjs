// Toma capturas del sistema con Chrome sin ventana (protocolo DevTools) y dibuja recuadros
// rojos numerados sobre los elementos que explica el manual, como en los manuales de bioaxis-lab.
//
// Uso: node docs/manuales/herramientas/capturar.mjs pasos.json carpeta-salida
//
// Cada paso es un objeto:
//   {pantalla:[ancho,alto], movil:true}        tamaño de la ventana (movil = celular con pantalla táctil)
//   {ir:"/ruta", espera:2000}                    abrir una página del sistema
//   {entrar:"correo"}                            iniciar sesión con la clave de demostración
//   {salir:true}                                 cerrar sesión
//   {js:"código", espera:500}                   ejecutar código en la página
//   {clic:"selector"} {escribir:"texto"}         clic real del mouse / teclear
//   {esperar:800}
//   {captura:"nombre", marcas:[{sel:"selector", n:1, texto:"opcional"}], completa:false, recorte:"selector"}
import { spawn } from 'node:child_process'
import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs'
import { homedir, tmpdir } from 'node:os'

const [, , archivo, salida] = process.argv
const pasos = JSON.parse(readFileSync(archivo, 'utf8'))
const BASE = process.env.BASE || 'https://localhost'
const CLAVE = process.env.CLAVE || 'Demo#Lab2026'
mkdirSync(salida, { recursive: true })

const candidatos = [process.env.CHROME, `${homedir()}/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`, '/usr/bin/chromium-browser', '/usr/bin/google-chrome']
const CH = candidatos.find((c) => c && existsSync(c))
const PUERTO = 9400 + Math.floor(Math.random() * 300)
const perfil = `${tmpdir()}/capturas-perfil-${PUERTO}`
rmSync(perfil, { recursive: true, force: true })
const ch = spawn(CH, ['--headless=new', `--remote-debugging-port=${PUERTO}`, '--ignore-certificate-errors', `--user-data-dir=${perfil}`,
  '--no-first-run', '--hide-scrollbars', '--lang=es-PE', '--font-render-hinting=none', 'about:blank'], { stdio: 'ignore' })
const dormir = (ms) => new Promise((r) => setTimeout(r, ms))

let info
for (let i = 0; i < 60 && !info; i++) {
  await dormir(250)
  try { info = (await (await fetch(`http://127.0.0.1:${PUERTO}/json`)).json()).find((t) => t.type === 'page') } catch {}
}
const ws = new WebSocket(info.webSocketDebuggerUrl)
await new Promise((r) => (ws.onopen = r))
let sec = 0
const pend = {}
const errores = []
ws.onmessage = (e) => {
  const m = JSON.parse(e.data)
  if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id] }
  if (m.method === 'Runtime.exceptionThrown') errores.push('EXCEPCIÓN ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 200))
}
const cmd = (method, params = {}) => new Promise((r) => { const id = ++sec; pend[id] = r; ws.send(JSON.stringify({ id, method, params })) })
const evaluar = async (expr) => {
  const r = await cmd('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })
  if (r.result?.exceptionDetails) throw new Error('JS: ' + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text))
  return r.result?.result?.value
}
await cmd('Page.enable'); await cmd('Runtime.enable')

let ancho = 1366, alto = 768, movil = false
const ventana = () => cmd('Emulation.setDeviceMetricsOverride', { width: ancho, height: alto, deviceScaleFactor: movil ? 2 : 1, mobile: movil })
await ventana()

// Recuadros rojos numerados (se dibujan en una capa encima de la página y se quitan después de la captura)
const MARCAR = (marcas) => `(()=>{
  document.getElementById('__marcas')?.remove()
  const capa=document.createElement('div');capa.id='__marcas';
  capa.style.cssText='position:fixed;inset:0;pointer-events:none;z-index:2147483647';
  const faltan=[]
  for(const m of ${JSON.stringify(marcas)}){
    let el=null
    if(m.texto){el=[...document.querySelectorAll(m.sel)].find(e=>e.textContent.trim().includes(m.texto)&&e.offsetParent!==null)}
    else{el=[...document.querySelectorAll(m.sel)].find(e=>e.offsetParent!==null||getComputedStyle(e).position==='fixed')}
    if(!el){faltan.push(m.n+':'+m.sel+(m.texto?'['+m.texto+']':''));continue}
    const r=el.getBoundingClientRect(),p=m.pad??4
    const b=document.createElement('div')
    b.style.cssText='position:fixed;border:3px solid #E0131B;border-radius:6px;box-sizing:border-box;'+
      'left:'+(r.left-p)+'px;top:'+(r.top-p)+'px;width:'+(r.width+2*p)+'px;height:'+(r.height+2*p)+'px'
    const c=document.createElement('div'),lado=m.lado||'derecha'
    let x=lado==='izquierda'?r.left-p-30:r.right+p+4, y=r.top+r.height/2-13
    if(lado==='abajo'){x=r.left+r.width/2-13;y=r.bottom+p+4}
    if(lado==='arriba'){x=r.left+r.width/2-13;y=r.top-p-30}
    x=Math.max(2,Math.min(innerWidth-28,x));y=Math.max(2,Math.min(innerHeight-28,y))
    c.textContent=m.n
    c.style.cssText='position:fixed;width:26px;height:26px;border-radius:50%;background:#E0131B;color:#fff;'+
      'font:700 14px/26px Arial,sans-serif;text-align:center;box-shadow:0 0 0 2px #fff;left:'+x+'px;top:'+y+'px'
    capa.append(b,c)
  }
  document.body.append(capa)
  return faltan.join(' ')
})()`

for (const p of pasos) {
  if (p.pantalla) { [ancho, alto] = p.pantalla; movil = !!p.movil; await ventana() }
  if (p.ua) await cmd('Emulation.setUserAgentOverride', { userAgent: p.ua, platform: 'iPhone' })
  if (p.ir) { await cmd('Page.navigate', { url: p.ir.startsWith('http') ? p.ir : BASE + p.ir }); await dormir(p.espera ?? 2200) }
  if (p.entrar) {
    if (!(await evaluar('location.href')).startsWith(BASE)) { await cmd('Page.navigate', { url: BASE + '/ingresar' }); await dormir(1500) }
    const st = await evaluar(`(async()=>{await fetch('/api/auth/me');const t=decodeURIComponent((document.cookie.match(/XSRF-TOKEN=([^;]+)/)||[])[1]||'');
      const r=await fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json','X-XSRF-TOKEN':t},body:JSON.stringify({email:${JSON.stringify(p.entrar)},password:${JSON.stringify(p.clave || CLAVE)}})});return r.status})()`)
    if (st !== 200) console.log('ERROR al entrar como', p.entrar, st)
    await dormir(400)
  }
  if (p.salir) {
    await evaluar(`(async()=>{const t=decodeURIComponent((document.cookie.match(/XSRF-TOKEN=([^;]+)/)||[])[1]||'');await fetch('/api/auth/logout',{method:'POST',headers:{'X-XSRF-TOKEN':t}});sessionStorage.clear();return 1})()`)
    await dormir(300)
  }
  if (p.js) { const v = await evaluar(p.js); if (p.ver) console.log(p.ver, JSON.stringify(v)); await dormir(p.espera ?? 300) }
  if (p.clic) {
    const pos = await evaluar(`(()=>{const e=document.querySelector(${JSON.stringify(p.clic)});if(!e)return null;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()`)
    if (!pos) { console.log('No encontré', p.clic); continue }
    for (const type of ['mousePressed', 'mouseReleased']) await cmd('Input.dispatchMouseEvent', { type, x: pos[0], y: pos[1], button: 'left', clickCount: 1 })
    await dormir(p.espera ?? 250)
  }
  if (p.escribir) { await cmd('Input.insertText', { text: p.escribir }); await dormir(150) }
  if (p.esperar) await dormir(p.esperar)
  if (p.captura) {
    if (p.arriba !== false && !p.sinScroll) await evaluar('scrollTo(0,0)')
    if (p.scroll) { await evaluar(`(()=>{const e=document.querySelector(${JSON.stringify(p.scroll)});if(e)e.scrollIntoView({block:'start'});scrollBy(0,-${p.margen ?? 16});return 1})()`); await dormir(500) }
    if (p.bajar) { await evaluar(`scrollTo(0,${p.bajar})`); await dormir(500) }
    let faltan = ''
    if (p.marcas?.length) faltan = await evaluar(MARCAR(p.marcas))
    if (faltan) console.log(`  ${p.captura}: no encontré marcas -> ${faltan}`)
    await dormir(200)
    const opt = { format: 'png' }
    if (p.recorte) {
      const r = await evaluar(`(()=>{const e=document.querySelector(${JSON.stringify(p.recorte)});if(!e)return null;const r=e.getBoundingClientRect();return {x:r.left+scrollX-12,y:r.top+scrollY-12,width:r.width+24,height:r.height+24,scale:1}})()`)
      if (r) { opt.clip = r; opt.captureBeyondViewport = true }
    }
    if (p.completa) {
      const h = await evaluar('Math.min(document.documentElement.scrollHeight, 4200)')
      opt.clip = { x: 0, y: 0, width: ancho, height: h, scale: 1 }; opt.captureBeyondViewport = true
    }
    const r = await cmd('Page.captureScreenshot', opt)
    writeFileSync(`${salida}/${p.captura}.png`, Buffer.from(r.result.data, 'base64'))
    await evaluar("document.getElementById('__marcas')?.remove(),1")
    console.log('captura', p.captura)
  }
}
if (errores.length) console.log('ERRORES EN LA PÁGINA:\n' + [...new Set(errores)].join('\n'))
ws.close(); ch.kill()
await new Promise((r) => { ch.on('exit', r); setTimeout(r, 3000) })
try { rmSync(perfil, { recursive: true, force: true }) } catch {}
process.exit(0)
