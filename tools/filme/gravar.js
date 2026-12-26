// grava o filme quadro a quadro dentro do proprio app (tempo falso, nada depende da velocidade do computador)
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], A = window.aprumo, FPS = 30, W = 1280, H = 720, E = 1.5, lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sua = q => q * q * (3 - 2 * q), dorme = t => new Promise(r => setTimeout(r, t));
const SERVE = 'http://127.0.0.1:4199'; const LOOK = { paleto: 's2', colete: null, camisa: 'c1', calca: 's2', sapato: 'p1', relogio: 'r1', abotoadura: 'a1' };
// ---- pinta os textos e botoes do app por cima da cena (o vidro ja vem da propria cena)
const tela = document.createElement('canvas'); tela.width = W * E; tela.height = H * E; const x = tela.getContext('2d'), ant = document.createElement('canvas'); ant.width = tela.width; ant.height = tela.height; const letras = new Map();
const limpa = c => c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent';
function texto(n, cs, k) {
  const t = n.data; if (!t.trim()) return; const r = document.createRange(), linhas = []; let i = 0;
  for (const m of t.matchAll(/\S+\s*/g)) { r.setStart(n, m.index); r.setEnd(n, m.index + m[0].trimEnd().length); const b = r.getBoundingClientRect(); if (!b.width) continue; const u = linhas.at(-1); if (u && Math.abs(u.y - b.top) < 3) u.t += ' ' + m[0].trim(); else linhas.push({ x: b.left, y: b.top, h: b.height, t: m[0].trim() }); }
  x.font = `${cs.fontWeight} ${parseFloat(cs.fontSize) * k}px ${cs.fontFamily}`; x.letterSpacing = (parseFloat(cs.letterSpacing) || 0) * k + 'px'; x.fillStyle = cs.color; x.textBaseline = 'alphabetic'; x.textAlign = 'left';
  for (const l of linhas) { const q = x.measureText(l.t), a = q.fontBoundingBoxAscent, d = q.fontBoundingBoxDescent; x.fillText(l.t, l.x, l.y + (l.h - a - d) / 2 + a); }
}
function pinta(el) {
  if (el.nodeType === 3) { const p = el.parentElement, k = p.offsetWidth ? p.getBoundingClientRect().width / p.offsetWidth : 1; return texto(el, getComputedStyle(p), k); }
  if (el.nodeType !== 1 || /^(SCRIPT|CANVAS|STYLE|LABEL-X)$/.test(el.tagName)) return; const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < .01) return; const b = el.getBoundingClientRect();
  x.save(); x.globalAlpha *= +cs.opacity; const raio = Math.min(parseFloat(cs.borderTopLeftRadius) || 0, b.width / 2, b.height / 2), cx = () => { x.beginPath(); x.roundRect(b.left, b.top, b.width, b.height, /%/.test(cs.borderTopLeftRadius) ? b.width / 2 : raio); };
  if (!el.dataset.vidro && b.width) {
    let f = limpa(cs.backgroundColor) ? cs.backgroundColor : null; if (!f && cs.backgroundImage.startsWith('repeating')) f = cs.backgroundImage.match(/rgb\([^)]+\)/)?.[0]; const s = cs.boxShadow;
    if (f) { cx(); if (s !== 'none' && !s.includes('inset')) { x.save(); x.shadowColor = s.match(/rgba?\([^)]+\)/)[0]; x.shadowBlur = 6 * E; x.shadowOffsetY = E; x.fillStyle = f; x.fill(); x.restore(); } else { x.fillStyle = f; x.fill(); } }
    if (s.includes('inset')) { const w = parseFloat(s.match(/0px 0px 0px (\d+)px/)?.[1] ?? 1); x.beginPath(); x.roundRect(b.left + w / 2, b.top + w / 2, b.width - w, b.height - w, Math.max(0, raio - w / 2)); x.strokeStyle = s.match(/rgba?\([^)]+\)/)[0]; x.lineWidth = w; x.stroke(); }
    const bt = parseFloat(cs.borderTopWidth); if (bt && cs.borderTopStyle === 'solid') { x.fillStyle = cs.borderTopColor; x.fillRect(b.left, b.top, b.width, bt); }
  }
  if (/auto|hidden|scroll/.test(cs.overflowY)) { cx(); x.clip(); }
  if (el.tagName === 'IMG' && el.complete && el.naturalWidth) { const cobre = cs.objectFit === 'cover', k = (cobre ? Math.max : Math.min)(b.width / el.naturalWidth, b.height / el.naturalHeight), w = el.naturalWidth * k, h = el.naturalHeight * k; if (cobre) { cx(); x.clip(); } x.drawImage(el, b.left + (b.width - w) / 2, b.top + (b.height - h) * (cobre ? .12 : .5), w, h); }
  else if (el.tagName === 'svg') { x.translate(b.left, b.top); x.scale(b.width / 20, b.height / 20); x.strokeStyle = cs.color; x.lineWidth = 2; x.lineCap = x.lineJoin = 'round'; x.stroke(new Path2D(el.querySelector('path').getAttribute('d'))); }
  else if (el.tagName === 'INPUT') { const v = el.value || el.placeholder; x.beginPath(); x.rect(b.left + 12, b.top, b.width - 20, b.height); x.clip(); x.font = `400 ${cs.fontSize} ${cs.fontFamily}`; x.letterSpacing = '0px'; x.fillStyle = el.value ? cs.color : '#8a8178'; x.textBaseline = 'middle'; x.fillText(v, b.left + 14, b.top + b.height / 2 + 1); }
  else for (const f of el.childNodes) pinta(f);
  x.restore();
}
// ---- o dedo
const dedo = { x: W * .62, y: H * .8, de: null, ate: null, t0: 0, d: .5, op: 0, alvoOp: 0, aperta: 0, onda: 9 };
const meio = s => { const e = typeof s === 'string' ? $(s) : s, b = e.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; };
function pintaDedo(dt) {
  if (dedo.ate) { const q = sua(lim((T - dedo.t0) / dedo.d)); dedo.x = dedo.de[0] + (dedo.ate[0] - dedo.de[0]) * q; dedo.y = dedo.de[1] + (dedo.ate[1] - dedo.de[1]) * q; if (q >= 1) dedo.ate = null; }
  dedo.op += (dedo.alvoOp - dedo.op) * (1 - Math.exp(-9 * dt)); dedo.onda += dt; dedo.aperta *= Math.exp(-7 * dt); if (dedo.op < .01) return; const r = 17 - 4 * dedo.aperta;
  x.save(); if (dedo.onda < .5) { const q = dedo.onda / .5; x.globalAlpha = dedo.op * (1 - q) * .8; x.beginPath(); x.arc(dedo.x, dedo.y, 14 + 28 * q, 0, 7); x.strokeStyle = '#fff'; x.lineWidth = 2.5; x.stroke(); }
  x.globalAlpha = dedo.op; x.shadowColor = 'rgba(40,28,16,.45)'; x.shadowBlur = 14 * E; x.shadowOffsetY = 3 * E; x.beginPath(); x.arc(dedo.x, dedo.y, r, 0, 7); x.fillStyle = 'rgba(255,255,255,.66)'; x.fill(); x.shadowColor = 'transparent'; x.strokeStyle = 'rgba(255,255,255,.98)'; x.lineWidth = 1.5; x.stroke(); x.restore();
}
const vai = (p, d = .5) => { dedo.de = [dedo.x, dedo.y]; dedo.ate = p; dedo.t0 = T; dedo.d = d; dedo.alvoOp = 1; }, some = () => { dedo.alvoOp = 0; }, toque = f => { dedo.aperta = 1; dedo.onda = 0; toques.push(+T.toFixed(3)); f?.(); };
let T = 0, corte = 9, toques = []; const cortes = [];
const titulo = { op: 0 };
// ---- roteiro: [instante dentro da cena, acao]
const tela3d = (X, Y, Z = 0) => { const v = A.camera.position.clone().set(X, Y, Z).project(A.camera); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
const digita = (sel, t, q) => { $(sel).value = t.slice(0, Math.round(t.length * lim(q))); };
const item = id => A.armario.itens.find(i => i.p.id === id);
const cartao = id => $(`#cartoes [data-id=${id}]`);
function cenas(F) {
  const D = F.map(f => f.d);
  return [
    { d: .5 + D[0] + .35, voz: .5, ini: async () => { await A.abreAbertura(); A.abertura.centro = true; A.abertura.fixo = 0; }, q: t => { A.abertura.fixo = .15 * sua(lim((t - .9) / 5)); } },
    { d: D[1] + .5, voz: .05, seg: true, q: (t, d) => { const a = .15 * sua(lim((D[0] + .85 - .9) / 5)); A.abertura.fixo = a + (.372 - a) * sua(lim(t / d)) * .6 + (.372 - a) * lim(t / d) * .4; } },
    { d: 3.35, voz: .1, ini: async () => { A.abertura.fixo = undefined; A.abertura.termina(); $('#abertura').hidden = true; document.body.classList.remove('abertura'); A.ver('closet'); A.armario.porta = A.armario.alvoPorta = 1; A.armario.fecha(1); A.mostraPeca(null); dedo.x = 760; dedo.y = 600; A.cl.a = .34; A.cl.alvo = .22; },
      ev: [[.35, () => { const p = A.armario.itens[0].it.position.clone(); item('s2').it.getWorldPosition(p); vai(tela3d(p.x, p.y - .42, p.z), .65); }], [1.1, () => toque(() => A.mostraPeca(item('s2')))], [1.9, () => vai(meio('#vestir'), .75)], [2.85, () => toque()]] },
    { d: D[2] - 3.25 + .55, ini: async () => { await A.man.vestir({ ...LOOK, paleto: null, calca: null, abotoadura: null }, B(), false); A.ver('corpo'); A.abrir('ternos'); A.escolhe(item('s2').p); await dorme(400); A.ir(-.15); A.gira(.32); }, ev: [[.3, some]] },
    { d: D[3] + .5, voz: .05, seg: true, ev: [[.0, () => vai(meio('#abas [data-a=camisas]'), .5)], [.62, () => toque(() => A.abrir('camisas'))], [.75, () => vai([meio('#cartoes')[0] - 72, 480], .6)], [1.65, () => toque(() => cartao('c5').click())], [2.7, () => vai([760, 400], .5)], [3.25, () => toque()], [3.35, () => { vai([480, 392], 1.0); A.gira(-2.4); }], [4.45, () => { vai([700, 396], .9); A.gira(.32); }], [5.4, some]], q: t => { if (t > .8) $('#cartoes').scrollTop = 150 * sua(lim((t - .85) / .55)); } },
    { d: D[4] + 1.35, voz: .1, seg: true, ev: [[.0, () => vai(meio('#vistas [data-v=gola]'), .45)], [.5, () => toque(() => A.ver('gola'))], [1.15, () => vai(meio('#vistas [data-v=tecido]'), .35)], [1.6, () => toque(() => A.ver('tecido'))], [2.35, () => vai(meio('#vistas [data-v=pulso]'), .35)], [2.75, () => toque(() => A.ver('pulso'))], [3.3, some]] },
    { d: D[5] + .6, voz: .1, seg: true, ini: async () => { A.ver('corpo'); }, ev: [[.3, () => vai([meio('#medidor')[0], meio('#medidor')[1] + 6], .6)], [2.35, () => vai([meio('#nota')[0] + 60, meio('#nota')[1] + 26], .6)], [4.3, some]] },
    { d: D[6] + 1.2, voz: .1, seg: true, ev: [[.2, () => vai(meio('#texto'), .5)], [.8, () => toque()], [2.45, () => vai(meio('#pedir button'), .35)], [2.95, () => toque(() => $('#pedir').requestSubmit())], [3.6, some], [3.4, () => A.gira(-.25)], [4.8, () => A.gira(.32)]], q: t => { if (t > .9 && t < 2.6) digita('#texto', 'Casamento de dia', (t - .95) / 1.35); } },
    { d: D[7] + 1.5, voz: .1, seg: true, ev: [[.0, () => vai(meio('#salvar'), .4)], [.5, () => toque(() => { $('#salvar').click(); $('#caixa').querySelector('input')?.blur(); })], [1.65, () => vai(meio('#confirma'), .3)], [2.1, () => toque(() => $('#fsalvar').requestSubmit())], [2.7, some], [2.75, () => vai([104, 200], .6)], [3.6, () => toque()], [4.1, some]], q: t => { if (t > .7 && t < 1.7) digita('#nome', 'Casamento de sábado', (t - .75) / .8); } },
    { d: D[8] + 2.3, voz: .35, ini: async () => { some(); dedo.op = 0; await A.abreAbertura(); A.abertura.centro = false; A.abertura.fixo = .97; }, q: (t, d) => { A.abertura.fixo = .985 + .015 * sua(lim(t / d)); titulo.op = sua(lim((t - .25) / .8)); } }];
}
const B = () => { const c = A.cat, o = {}; for (const k of ['ternos', 'camisas', 'sapatos', 'acessorios']) for (const p of c[k]) o[p.id] = p; return o; };
function pintaTitulo() {
  if (titulo.op < .01) return; const f = '"Segoe UI Variable Display","Segoe UI",system-ui,sans-serif'; x.save(); x.globalAlpha = titulo.op; x.fillStyle = '#231f1b'; x.textBaseline = 'alphabetic'; x.letterSpacing = '-4.5px'; x.font = `600 124px ${f}`; x.fillText('Aprumo', 122, 372 + 14 * (1 - titulo.op)); x.letterSpacing = '-.5px'; x.font = `500 27px ${f}`; x.fillStyle = '#4b433b'; x.fillText('Veja o look pronto antes de vestir.', 130, 424 + 20 * (1 - titulo.op)); x.restore();
}
export async function grava({ pula = 1, so = null, falas }) {
  if (innerWidth !== W || innerHeight !== H) throw new Error(`tela ${innerWidth}x${innerHeight}`); while (!A.man.pronto) await dorme(200); A.parar(); document.addEventListener('visibilitychange', e => e.stopImmediatePropagation(), true);
  A.renderer.setPixelRatio(E); A.renderer.setSize(W, H, false); A.vidro.it.clear(); const es = document.createElement('style'); es.textContent = '.fala,#pular,#aviso{display:none!important}'; document.head.append(es);
  for (const i of A.cat.camisas) new Image().src = `miniaturas/camisa-${i.id}.webp`;
  // o salvar do filme nao grava nada no banco
  const de = window.fetch, postos = []; let n = 0; window.fetch = async (u, o) => { if (!String(u).startsWith('/api/looks')) return de(u, o); const j = v => new Response(JSON.stringify(v), { status: 200, headers: { 'content-type': 'application/json' } }); if (o?.method === 'POST') { const b = JSON.parse(o.body); const l = { id: ++n, ...b }; postos.unshift(l); return j(l); } return j(postos); };
  await A.veste({ ...LOOK, paleto: 's1', calca: 's1' }); const L = cenas(falas), marcas = []; let quadroN = 0; const total = L.reduce((s, c) => s + c.d, 0), envios = new Set(); window.andou = { n: 0, total: Math.round(total * FPS), fim: false };
  for (const [ci, c] of L.entries()) {
    const t0 = T; if (c.voz !== undefined) marcas.push(+(t0 + c.voz).toFixed(3)); if (!c.seg && ci) { ant.getContext('2d').drawImage(tela, 0, 0); corte = 0; cortes.push(+t0.toFixed(3)); } await c.ini?.(); const ev = (c.ev ?? []).slice().sort((a, b) => a[0] - b[0]); const nq = Math.round(c.d * FPS);
    for (let k = 0; k < nq; k++) {
      const t = k / FPS, dt = 1 / FPS; while (ev.length && ev[0][0] <= t) { ev.shift()[1](); await dorme(pula > 1 ? 60 : 30); } c.q?.(t, c.d);
      for (const a of document.getAnimations()) { if (a.playState === 'finished') continue; a.pause(); const f = a.effect?.getComputedTiming().endTime ?? 0, z = (a.currentTime ?? 0) + 1000 * dt; if (z >= f) a.finish(); else a.currentTime = z; }
      const vale = quadroN % pula === 0 && (!so || so.includes(ci)); A.passo(dt, !vale); T += dt; corte += dt;
      if (vale) {
        x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(A.renderer.domElement, 0, 0, tela.width, tela.height); x.setTransform(E, 0, 0, E, 0, 0); for (const f of document.body.children) if (f.id !== 'abertura') pinta(f); pintaTitulo(); pintaDedo(dt * pula); if (corte < .4) { x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1 - sua(lim(corte / .4)); x.drawImage(ant, 0, 0); x.restore(); }
        const blob = await new Promise(r => tela.toBlob(r, 'image/jpeg', .95)), nome = Math.round(quadroN / pula); const manda = (v = 0) => de(`${SERVE}/q/${pula > 1 ? 'p' : 'f'}/${nome}`, { method: 'POST', headers: { 'content-type': 'text/plain' }, body: blob }).catch(async z => { if (v > 4) throw z; await dorme(150); return manda(v + 1); }), e = manda().finally(() => envios.delete(e)); envios.add(e); if (envios.size > 3) await Promise.race(envios);
      }
      quadroN++; andou.n = quadroN; if (quadroN % 10 === 0) await dorme(0);
    }
  }
  await Promise.all(envios); const r = { marcas, toques, cortes, total: +T.toFixed(3), quadros: quadroN }; await de(`${SERVE}/marcas`, { method: 'POST', body: JSON.stringify(r) }); andou.fim = true; window.fetch = de; return r;
}
