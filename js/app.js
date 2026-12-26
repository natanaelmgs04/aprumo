import * as THREE from 'three'; import { criarCena } from './cena.js'; import { montarCloset } from './closet.js'; import { Abertura, LOOK } from './abertura.js'; import { Armario } from './armario.js'; import { Vidro } from './vidro.js'; import { Manequim, abre, modeloDe } from './vestir.js'; import { noNavegador, noServidor } from './looks.js'; import { PARTES, analisar, completa, indice, sugerir, valido } from './regras.js';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], cria = (t, p = {}, ...f) => { const e = Object.assign(document.createElement(t), p); e.append(...f.filter(x => x != null)); return e; };
const aviso = $('#aviso'); let some; const diz = (t, ms = 0) => { clearTimeout(some); aviso.hidden = !t; aviso.textContent = t || ''; if (ms) some = setTimeout(() => { aviso.hidden = true; }, ms); };
let c; try { c = criarCena($('#palco')); } catch (e) { console.error(e); diz('Este navegador não conseguiu abrir o 3D. Ative a aceleração gráfica nas configurações ou tente outro navegador.'); throw e; }
const { scene, camera, renderer } = c, estudio = montarCloset(scene), giro = new THREE.Group(); scene.add(giro); giro.add(estudio.pes);
const vidro = new Vidro(renderer), man = new Manequim(giro, renderer), calmo = matchMedia('(prefers-reduced-motion:reduce)').matches, estreito = matchMedia('(max-width:1020px)');
// camera: a vista cabe no espaco livre entre os paineis
const V = { corpo: { y: .86, h: 1.86, l: .74 }, gola: { y: 1.37, h: .46, l: .42, a: .22 }, tecido: { y: 1.20, x: .10, h: .15, l: .13, a: .25 }, sapato: { y: .06, h: .34, l: .52, a: .55, e: .32 }, pulso: { y: .872, x: .105, h: .27, l: .25, a: -1.12, e: .08 }, closet: { y: 1.19, h: 2.62, l: 3.15, e: .05 }, mesa: { y: 1.02, x: .77, h: .42, l: .42, e: .5 }, varao: { y: 1.10, x: -.36, h: 2.0, l: 1.75, e: .05 } };
const armario = new Armario(renderer), cl = { a: .30, alvo: .30 }; scene.add(armario.g);
const abertura = new Abertura({ c, armario, estudio, giro, man, raiz: $('#abertura') });
let aprontou = 0, vista = 'corpo', alvo = { a: .32, e: .03 }, vel = 0, livre = null; const est = { a: .32, e: .03, x: 0, y: .86, d: 0, cx: 0, cy: 0 };
function medeLivre() { const W = innerWidth, H = innerHeight; if (vista === 'closet') { livre = { l: 8, r: W - 8, t: estreito.matches ? 104 : 74, b: H - (estreito.matches ? 150 : 160) }; return; }
  if (estreito.matches) { const b = document.body.classList.contains('ficha') ? $('#ficha') : $('#bandeja'); livre = { l: 8, r: W - 8, t: 104, b: H - b.offsetHeight - 88 }; if (livre.b - livre.t < 130) livre.b = livre.t + 130; } else livre = { l: 348, r: W - 336, t: 78, b: H - 92 }; }
const dist = v => { const t = Math.tan(camera.fov * Math.PI / 360), H = innerHeight; return Math.max(v.h * H / (livre.b - livre.t), v.l * H / (livre.r - livre.l)) / 2 / t; };
function ver(n) {
  if (n === 'closet' && !armario.pronto) return diz('O closet ainda está carregando.', 2500); if (n !== 'closet' && !man.pronto) return diz('O manequim ainda está carregando.', 2500); const era = vista; vista = n; document.body.classList.toggle('closet', n === 'closet');
  if (n === 'closet') { ficha(false); armario.usando(look); if (era !== 'closet') { armario.porta = 0; armario.alvoPorta = 1; armario.fecha(0); est.d = 0; } armario.g.visible = estudio.movel.visible = true; giro.visible = estudio.manchas.visible = false; c.sombra(1.95, .55); $$('#vistas button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === n)); return; }
  if (era === 'closet') { mostraPeca(null); armario.g.visible = estudio.movel.visible = false; giro.visible = estudio.manchas.visible = true; est.d = 0; c.sombra(1.5); }
  if (n === 'corpo' && ['pulso', 'closet'].includes(era)) alvo.a = .32 + Math.round((est.a - .32) / (2 * Math.PI)) * 2 * Math.PI; const v = V[n]; if (v.a !== undefined) alvo.a = v.a + Math.round((est.a - v.a) / (2 * Math.PI)) * 2 * Math.PI; alvo.e = v.e ?? .03; vel = 0; $$('#vistas button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === n)); }
$$('#vistas button').forEach(b => b.onclick = () => ver(b.dataset.v));
const p = $('#palco'); let pega = null, ini = null;
p.onpointerdown = e => { pega = ini = [e.clientX, e.clientY]; p.setPointerCapture(e.pointerId); vel = 0; if (document.body.classList.contains('ficha')) ficha(false); };
p.onpointermove = e => { if (!pega) return; const k = 5 / Math.min(innerWidth, 900), dx = (e.clientX - pega[0]) * k; if (vista === 'closet') { cl.alvo = Math.min(.75, Math.max(-.75, cl.alvo + dx * .6)); pega = [e.clientX, e.clientY]; return; } alvo.a += dx; vel = dx * 30; alvo.e = Math.min(.5, Math.max(-.04, alvo.e + (e.clientY - pega[1]) * k * .3)); pega = [e.clientX, e.clientY]; };
p.onpointerup = e => { pega = null; if (vista === 'closet' && ini && Math.hypot(e.clientX - ini[0], e.clientY - ini[1]) < 7) { raio.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), camera); const i = armario.toca(raio); if (i && i === armario.sel) vesteCabide(); else mostraPeca(i); } };
p.onpointercancel = () => pega = null; const raio = new THREE.Raycaster();
// ---- closet: escolher no cabide
function mostraPeca(i) { armario.escolhe(i); if (i?.aba === 'acessorios') cl.alvo = 0; armario.usando(look); $('#vestir').disabled = !i; const usa = i && Object.values(look).includes(i.p.id); $('#vestir').textContent = usa ? 'Ver no corpo' : 'Vestir'; $('#nomeCabide').textContent = i ? i.p.nome : 'Toque numa peça'; }
const anda = s => { const l = armario.itens, n = l.indexOf(armario.sel); mostraPeca(l[n < 0 ? (s > 0 ? 0 : l.length - 1) : (n + s + l.length) % l.length]); }; $('#antes').onclick = () => anda(-1); $('#depois').onclick = () => anda(1);
function vesteCabide() { const i = armario.sel; if (!i) return; if (!man.pronto) return diz('O manequim ainda está carregando.', 2500); const ja = Object.values(look).includes(i.p.id); if (i.aba === 'ternos') modo = 'tudo'; ver({ acessorios: 'pulso', sapatos: 'sapato' }[i.aba] ?? 'corpo'); abrir(i.aba); if (!ja) escolhe(i.p); } $('#vestir').onclick = vesteCabide;
addEventListener('keydown', e => { if (/INPUT/.test(e.target.tagName) || $('#caixa').open) return; if (vista === 'abertura') { if (e.key === 'Escape' && !$('#cinema').open) entra(); return; } if (vista === 'closet') { if (e.key === 'ArrowLeft') anda(-1); if (e.key === 'ArrowRight') anda(1); if (e.key === 'Escape') mostraPeca(null); return; } if (e.key === 'ArrowLeft') alvo.a -= .26; if (e.key === 'ArrowRight') alvo.a += .26; if (e.key === 'Escape') ficha(false); });
// ---- abertura: aparece na primeira visita e quando se toca no nome
async function abreAbertura() { if (!armario.pronto || vista === 'abertura') return; ficha(false); if (man.pronto) await man.vestir(LOOK, B, false); vista = 'abertura'; document.body.classList.remove('closet'); document.body.classList.add('abertura'); $('#abertura').hidden = false; abertura.comeca(); $('#abertura').focus({ preventScroll: true }); }
let saindo = false; async function entra() {
  if (saindo || vista !== 'abertura') return; saindo = true; try { localStorage.setItem('aprumo.abertura', '1'); } catch { } document.body.classList.add('troca'); await new Promise(r => setTimeout(r, calmo ? 0 : 330));
  abertura.termina(); $('#abertura').hidden = true; document.body.classList.remove('abertura'); ver('closet'); if (man.pronto) await man.vestir(look, B, false).catch(e => console.error(e)); document.body.classList.remove('troca'); saindo = false;
}
$$('.entrar').forEach(b => b.onclick = entra); $('#rever').onclick = async () => { document.body.classList.add('troca'); await new Promise(r => setTimeout(r, calmo ? 0 : 330)); try { await abreAbertura(); } finally { document.body.classList.remove('troca'); } };
// filme: enquanto ele passa, a cena 3D descansa
const cinema = $('#cinema'), fita = $('#cinema video'); $('#abreFilme').onclick = () => { cinema.showModal(); c.parar(); fita.currentTime = 0; fita.play().catch(() => { }); };
cinema.onclose = () => { fita.pause(); c.iniciar(); $('#abertura').focus({ preventScroll: true }); }; cinema.onclick = e => { if (e.target === cinema) cinema.close(); };
// lente da barra de abas: mola que estica com a velocidade
const lente = $('#lente'), L = { x: 0, v: 0, s: 1, puxa: null }; let aba = 'ternos';
const centro = b => b.offsetLeft + b.offsetWidth / 2;
function mola(dt) {
  const b = $(`#abas [data-a=${aba}]`), lg = b.offsetWidth + 10; if (lente.dataset.l !== String(lg)) { lente.style.width = lg + 'px'; lente.dataset.l = lg; } const x = L.puxa ?? centro(b);
  if (calmo || !L.x) { L.x = x; L.v = 0; } else for (let i = 0; i < 3; i++) { const h = dt / 3; L.v += ((x - L.x) * 260 - L.v * 19) * h; L.x += L.v * h; }
  const e = Math.min(.34, Math.abs(L.v) / 2600); L.s += ((L.puxa === null ? 1 : 1.12) - L.s) * (1 - Math.exp(-12 * dt)); lente.style.transform = `translateX(${L.x - lg / 2}px) scale(${(1 + e) * L.s},${(1 - e * .55) * L.s})`;
}
const abas = $('#abas'); let arr = null;
abas.addEventListener('pointerdown', e => { arr = { x: e.clientX, m: false, id: e.pointerId }; });
abas.addEventListener('pointermove', e => { if (!arr) return; if (!arr.m && Math.abs(e.clientX - arr.x) > 6) { arr.m = true; abas.setPointerCapture(arr.id); } if (arr.m) { const r = abas.getBoundingClientRect(), bs = $$('#abas button'); L.puxa = Math.min(centro(bs.at(-1)), Math.max(centro(bs[0]), e.clientX - r.left)); } });
const larga = () => { if (arr?.m) { const m = $$('#abas button').reduce((a, b) => Math.abs(centro(b) - L.puxa) < Math.abs(centro(a) - L.puxa) ? b : a); L.puxa = null; abrir(m.dataset.a); } arr = null; L.puxa = null; };
abas.addEventListener('pointerup', larga); abas.addEventListener('pointercancel', larga);
$$('#abas button').forEach(b => b.onclick = () => abrir(b.dataset.a));
let sombra = 9;
function quadro(dt) {
  if (vista === 'abertura') { abertura.quadro(dt); man.quadro(dt); return; }
  if (!pega) { alvo.a += vel * dt; vel *= Math.exp(-3.5 * dt); } medeLivre();
  const v = vista === 'closet' ? V[armario.sel?.aba === 'acessorios' ? 'mesa' : innerWidth < innerHeight ? 'varao' : 'closet'] : vista === 'corpo' && estreito.matches && document.body.classList.contains('ficha') ? { y: 1.36, h: .86, l: .6 } : V[vista], k = est.d ? 1 - Math.exp(-6.5 * dt) : 1, kg = 1 - Math.exp(-11 * dt), W = innerWidth, H = innerHeight, vai = (n, x, q = k) => { est[n] += (x - est[n]) * q; };
  vai('a', alvo.a, kg); vai('e', alvo.e, kg); vai('y', v.y); vai('x', v.x ?? 0); vai('d', dist(v)); vai('cx', W / 2 - (livre.l + livre.r) / 2); vai('cy', H / 2 - (livre.t + livre.b) / 2);
  if (vista === 'closet') { cl.a += (cl.alvo - cl.a) * kg; armario.g.rotation.y = cl.a; armario.quadro(dt, calmo); alvo.e = v.e; }
  giro.rotation.y = est.a; camera.setViewOffset(W, H, est.cx, est.cy, W, H); camera.position.set(est.x, est.y + Math.sin(est.e) * est.d, Math.cos(est.e) * est.d); camera.lookAt(est.x, est.y, 0);
  man.quadro(dt); mola(dt); if (Math.abs(sombra - est.a) > .002) { renderer.shadowMap.needsUpdate = true; sombra = est.a; }
}
// ---- armario
let cat, B, look = {}, modo = 'tudo', salvos = null;
const NOMES = { paleto: 'Paletó', colete: 'Colete', camisa: 'Camisa', calca: 'Calça', sapato: 'Sapatos', relogio: 'Relógio', abotoadura: 'Abotoaduras' }, grava = () => { try { localStorage.setItem('aprumo.look', JSON.stringify(look)); } catch { } };
async function veste(n, frase) {
  const novo = completa(Object.fromEntries(PARTES.map(k => [k, n[k] ?? null])), B), antes = look; look = novo; pinta(frase);
  try { await man.vestir(novo, B, !calmo); if (look === novo) grava(); } catch (e) { console.error(e); if (look === novo) { look = antes; pinta(); } diz(`Não foi possível carregar ${e.message}. Tente de novo.`, 4500); }
}
const desc = (k, x) => k === 'camisa' ? `Gola ${x.gola}, punho ${x.punho}` : x.tecido;
function pinta(frase) {
  const a = analisar(look, B), tem = PARTES.some(k => look[k]); $('#ocasiao').textContent = a.ocasiao; $('#medidor').replaceChildren(cria('i')); $('#medidor i').style.width = tem ? a.f * 20 + '%' : '0'; const g = a.f.toFixed(1).replace('.', ','); $('#medidor').setAttribute('aria-label', `Formalidade ${g} de 5`); $('#grau').textContent = `Formalidade ${g}`; $('#formal').hidden = !tem;
  $('#pecas').replaceChildren(...PARTES.filter(k => look[k]).map(k => { const x = B[look[k]], q = cria('i'); q.style.background = x.acento ? `repeating-linear-gradient(90deg,${x.cor} 0 4px,${x.acento} 4px 6px)` : x.cor; return cria('li', {}, q, cria('span', {}, x.nome, cria('small', { textContent: `${NOMES[k]}. ${desc(k, x)}` })), cria('button', { textContent: 'Tirar', ariaLabel: `Tirar ${NOMES[k].toLowerCase()}`, onclick: () => veste({ ...look, [k]: null }) })); }));
  const n = frase ? ['', frase] : a.notas[0] ?? ['', tem ? '' : 'Escolha uma peça do armário para começar a vestir.']; $('#nota').textContent = n[1]; $('#nota').hidden = !n[1]; $('#nota').className = n[0]; $('#salvar').disabled = !tem; $('#palco').setAttribute('aria-label', `Manequim com ${PARTES.filter(k => look[k]).map(k => `${NOMES[k].toLowerCase()} ${B[look[k]].nome.toLowerCase()}`).join(', ') || 'nenhuma peça'}. Arraste ou use as setas do teclado para girar.`); marca();
}
const usa = (t, id) => t === 'camisas' ? look.camisa === id : t === 'sapatos' ? look.sapato === id : t === 'acessorios' ? look.relogio === id || look.abotoadura === id : modo === 'tudo' ? look.paleto === id && look.calca === id : look[modo] === id;
const marca = () => $$('#cartoes [data-id]').forEach(b => b.setAttribute('aria-pressed', usa(aba, b.dataset.id)));
function escolhe(x) {
  if (aba === 'camisas') return veste({ ...look, camisa: usa(aba, x.id) ? null : x.id, abotoadura: x.punho === 'duplo' ? 'a1' : null }); if (aba === 'sapatos') return veste({ ...look, sapato: usa(aba, x.id) ? null : x.id });
  if (aba === 'acessorios') { if (x.tipo === 'abotoadura' && B[look.camisa]?.punho !== 'duplo') return diz('Abotoaduras pedem a camisa branca de punho duplo. Vista essa camisa primeiro.', 5000); return veste({ ...look, [x.tipo]: usa(aba, x.id) ? null : x.id }); }
  if (modo === 'tudo') return veste({ ...look, paleto: x.id, calca: x.id, colete: x.colete ? x.id : null }); veste({ ...look, [modo]: look[modo] === x.id ? null : x.id });
}
const cartao = (img, x, peq) => { const b = cria('button', { className: 'cartao', onclick: () => escolhe(x) }, cria('img', { src: `miniaturas/${img}-${x.id}.webp`, alt: '', loading: 'lazy' }), cria('b', { textContent: x.nome }), cria('small', { textContent: peq })); b.dataset.id = x.id; return b; };
function abrir(n) {
  const troca = n !== aba; aba = n; if (estreito.matches) ficha(false); $$('#abas button').forEach(b => b.setAttribute('aria-pressed', b.dataset.a === n)); const m = $('#modo'); m.hidden = n !== 'ternos';
  if (n === 'ternos') m.replaceChildren(...[['tudo', 'Conjunto'], ['paleto', 'Paletó'], ['calca', 'Calça'], ['colete', 'Colete']].map(([k, t]) => cria('button', { textContent: t, ariaPressed: String(modo === k), onclick: () => { modo = k; abrir('ternos'); } })));
  const fig = { tudo: 'terno', paleto: 'paleto', calca: 'calca', colete: 'colete' }[modo];
  if (n === 'looks') mostraLooks(); else $('#cartoes').replaceChildren(...(n === 'ternos' ? cat.ternos.filter(t => modo !== 'colete' || t.colete).map(t => cartao(fig, t, modo === 'tudo' ? `${t.colete ? 'Com colete, ' : ''}${t.tecido.toLowerCase()}`.replace(/^./, x => x.toUpperCase()) : t.tecido)) : n === 'camisas' ? cat.camisas.map(t => cartao('camisa', t, desc('camisa', t))) : n === 'acessorios' ? cat.acessorios.map(t => cartao('acessorio', t, t.tecido)) : cat.sapatos.map(t => cartao('sapato', t, t.tecido))));
  marca(); if (troca) { $('#cartoes').scrollTo(0, 0); if (n === 'sapatos') ver('sapato'); else if (n === 'acessorios') ver('pulso'); else if (['sapato', 'pulso', 'closet'].includes(vista)) ver('corpo'); } else if (vista === 'closet') ver('corpo');
}
let guarda;
async function mostraLooks() {
  const cx = $('#cartoes'), vazio = t => cx.replaceChildren(cria('p', { className: 'vazio', textContent: t }));
  if (!salvos) { vazio('Abrindo seus looks…'); try { salvos = await guarda.lista(); } catch (e) { if (aba === 'looks') vazio(e.message); return; } } if (aba !== 'looks') return;
  if (!salvos.length) return vazio('Nenhum look salvo ainda. Monte um e toque em Salvar look.');
  cx.replaceChildren(...salvos.map(l => {
    const ap = cria('button', { className: 'apaga', textContent: 'Apagar', ariaLabel: `Apagar ${l.nome}` }); let t; ap.onclick = async () => { if (!ap.classList.contains('certo')) { ap.classList.add('certo'); ap.textContent = 'Apagar mesmo?'; t = setTimeout(() => { ap.classList.remove('certo'); ap.textContent = 'Apagar'; }, 3500); return; } clearTimeout(t); try { await guarda.apaga(l.id); salvos = salvos.filter(x => x !== l); mostraLooks(); } catch (e) { diz(e.message, 4500); } };
    return cria('div', { className: 'cartao look' }, cria('button', { ariaLabel: `Vestir ${l.nome}`, onclick: () => { const ok = valido(l.pecas, cat); if (ok) { ver('corpo'); veste(ok); } else diz('Uma peça deste look saiu do armário.', 4500); } }, l.foto ? cria('img', { src: l.foto, alt: '' }) : null, cria('span', {}, cria('b', { textContent: l.nome }), l.ocasiao ? cria('small', { textContent: l.ocasiao }) : null)), ap);
  }));
}
const ficha = v => { document.body.classList.toggle('ficha', v); $('#abreFicha').setAttribute('aria-expanded', v); $('#abreFicha').textContent = v ? 'Fechar' : 'Seu look'; }; $('#abreFicha').onclick = () => ficha(!document.body.classList.contains('ficha'));
$('#pedir').onsubmit = async e => { e.preventDefault(); const b = $('#pedir button'), t = $('#texto').value; if (b.disabled) return; $('#texto').blur(); b.disabled = true; const s = (await guarda.pede(t, look).catch(() => null)) ?? sugerir(t, cat, look); b.disabled = false; ver('corpo'); veste(s.look, s.motivo); if (estreito.matches) diz(s.motivo, 7000), ficha(false); };
// foto do look: a propria cena, de frente, sem o vidro
function foto() {
  const r = giro.rotation.y; renderer.setPixelRatio(1); renderer.setSize(360, 480, false); giro.rotation.y = .32; camera.aspect = .75; camera.clearViewOffset(); camera.updateProjectionMatrix(); const d = 1.95 / 2 / Math.tan(camera.fov * Math.PI / 360); camera.position.set(0, .9, d); camera.lookAt(0, .9, 0); renderer.shadowMap.needsUpdate = true; renderer.render(scene, camera);
  const f = cria('canvas', { width: 360, height: 480 }); f.getContext('2d').drawImage(p, 0, 0); giro.rotation.y = r; c.medir(); renderer.shadowMap.needsUpdate = true; return f.toDataURL('image/jpeg', .86);
}
const caixa = $('#caixa'); $('#salvar').onclick = () => { ficha(false); $('#erro').textContent = ''; $('#nome').value = ''; $('#quando').value = $('#texto').value; caixa.showModal(); }; $('#cancela').onclick = () => caixa.close();
$('#fsalvar').onsubmit = async e => { e.preventDefault(); const b = $('#confirma'); b.disabled = true; try { const l = await guarda.salva({ nome: $('#nome').value, ocasiao: $('#quando').value, pecas: look, foto: foto() }); if (salvos) salvos.unshift(l); caixa.close(); abrir('looks'); diz(`${l.nome} está salvo em Looks.`, 3000); } catch (x) { $('#erro').textContent = x.message; } b.disabled = false; };
window.aprumo = { ...c, abertura, entra, abreAbertura, abrir, escolhe, passo: (dt, so) => { quadro(dt); if (so) return; renderer.render(scene, camera); vidro.desenhar(dt); }, gira: a => { alvo.a = a; }, get aprontou() { return aprontou; }, giro, armario, cl, mostraPeca, ver, man, veste, foto, vidro, ir: a => { alvo.a = est.a = a; vel = 0; }, get look() { return look; }, get cat() { return cat; } };
try {
  cat = await (await fetch('catalogo.json')).json(); B = indice(cat); guarda = 'local' in document.documentElement.dataset ? noNavegador(cat) : noServidor; let g = null; try { g = valido(JSON.parse(localStorage.getItem('aprumo.look')), cat); } catch { }
  look = g ?? cat.inicial; abrir('ternos'); pinta(); medeLivre(); mostraPeca(null); c.iniciar(quadro); c.depois(dt => vidro.desenhar(dt)); giro.visible = false; await armario.montar(cat); diz(''); let viu = calmo; try { viu ||= !!localStorage.getItem('aprumo.abertura'); } catch { } if (viu) ver('closet'); else await abreAbertura(); aprontou = performance.now(); await man.corpo(); await man.vestir(vista === 'abertura' ? LOOK : look, B, false); if (vista !== 'abertura') await man.vestir(look, B, false); man.pronto = true;
  (window.requestIdleCallback ?? setTimeout)(async () => { for (const m of ['paleto', 'calca', 'colete', 'loafer', ...new Set(cat.camisas.map(x => modeloDe('camisa', x)))]) await abre(m).catch(() => { }); });
} catch (e) { console.error(e); diz(`Não foi possível carregar ${e.message}. Recarregue a página para tentar de novo.`); }
