// abertura: a rolagem conduz a camera pela cena de verdade (closet, tecido, manequim se vestindo)
import * as THREE from 'three';
const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), faixa = (p, a, b) => lim((p - a) / (b - a)), sua = q => q * q * (3 - 2 * q);
export const CORTE = .56, LOOK = { paleto: 's2', colete: null, camisa: 'c1', calca: 's2', sapato: 'p1', relogio: 'r1', abotoadura: 'a1' };
// cada parada: p da rolagem, alvo x y z, giro a, elevacao e, altura h e largura l que precisam caber; ox oy = quanto a cena abre espaco para o texto
const CENA1 = [
  { p: 0, x: 0, y: 1.16, z: 0, a: 0, e: 0, h: 4.35, l: 2.75, ox: 0, oy: 0 },
  { p: .05, x: 0, y: 1.17, z: 0, a: 0, e: 0, h: 4.25, l: 2.7, ox: 0, oy: 0 },
  { p: .20, x: -.05, y: 1.25, z: 0, a: .16, e: .03, h: 2.7, l: 2.3, ox: .13, oy: .08 },
  { p: .31, x: -.06, y: 1.52, z: 0, a: .30, e: .05, h: 1.05, l: .82, ox: .13, oy: .10 },
  { p: .40, x: -.62, y: 1.50, z: .10, a: .22, e: .04, h: 1.10, l: .86, ox: .10, oy: .10 },
  { p: .48, x: -.40, y: 1.36, z: .62, a: .04, e: .02, h: 1.02, l: .74, ox: .06, oy: .04 },
  { p: CORTE, x: -.505, y: 1.215, z: .66, a: .04, e: .0, h: .062, l: .03, ox: 0, oy: 0 }];
const CENA2 = [
  { p: CORTE, x: .085, y: .70, z: .10, a: 0, e: 0, h: .062, l: .03, g: .0, ox: 0, oy: 0 },
  { p: .64, x: .085, y: .72, z: .10, a: 0, e: .02, h: .085, l: .045, g: .06, ox: 0, oy: 0 },
  { p: .72, x: 0, y: .92, z: 0, a: 0, e: .03, h: 2.05, l: .95, g: .42, ox: .09, oy: .09 },
  { p: .86, x: 0, y: .98, z: 0, a: 0, e: .03, h: 1.75, l: .85, g: -.25, ox: .09, oy: .09 },
  { p: .925, x: .085, y: .89, z: 0, a: 0, e: .08, h: .34, l: .24, g: -1.12, ox: .07, oy: .08 },
  { p: 1, x: 0, y: .88, z: 0, a: 0, e: .03, h: 2.0, l: 1.16, g: .34, ox: .10, oy: .11 }];
// curva que passa por todas as paradas sem passar do ponto
function curva(K, n, p, f = x => x) {
  const N = K.length; if (p <= K[0].p) return f(K[0][n]); if (p >= K[N - 1].p) return f(K[N - 1][n]); let i = 0; while (p > K[i + 1].p) i++;
  const v = j => f(K[j][n]), dl = j => (v(j + 1) - v(j)) / (K[j + 1].p - K[j].p), m = j => { if (j === 0 || j === N - 1) return 0; const a = dl(j - 1), b = dl(j); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
  const h = K[i + 1].p - K[i].p, t = (p - K[i].p) / h, t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * v(i) + (t3 - 2 * t2 + t) * h * m(i) + (3 * t2 - 2 * t3) * v(i + 1) + (t3 - t2) * h * m(i + 1);
}
export class Abertura {
  constructor({ c, armario, estudio, giro, man, raiz }) {
    Object.assign(this, { c, armario, estudio, giro, man, raiz }); this.p = 0; this.lado = 0; this.lupa = raiz.querySelector('#lupa'); this.dedo = null; this.lx = { x: 0, y: 0 };
    this.falas = [...raiz.querySelectorAll('[data-de]')].map(el => ({ el, de: +el.dataset.de, ate: +el.dataset.ate, v: -1 }));
    addEventListener('pointermove', e => { if (e.pointerType === 'mouse') this.dedo = [e.clientX, e.clientY]; }, { passive: true });
    // o nome fica em pe atras do closet
    const k = document.createElement('canvas'); k.width = 2048; k.height = 720; const x = k.getContext('2d'); x.fillStyle = '#2a251f'; x.textAlign = 'center'; x.font = '600 560px "Segoe UI Variable Display","Segoe UI",system-ui,sans-serif'; x.letterSpacing = '-18px'; const w = x.measureText('Aprumo').width; x.font = `600 ${Math.floor(560 * 1980 / w)}px "Segoe UI Variable Display","Segoe UI",system-ui,sans-serif`; x.fillText('Aprumo', 1024, 540);
    const t = new THREE.CanvasTexture(k); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; this.nome = new THREE.Mesh(new THREE.PlaneGeometry(2.62, 2.62 * 720 / 2048), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthWrite: false })); this.nome.position.set(0, 2.69 + 2.62 * (540 - 360) / 2048, -.9); this.nome.visible = false; c.scene.add(this.nome);
  }
  comeca() { this.p = this.raiz.scrollTop = 0; this.lado = 0; this.aquece = !!this.man.pronto; this.armario.escolhe(null); this.armario.usando({}); this.item = this.armario.itens.find(i => i.p.id === LOOK.paleto); this.armario.g.rotation.y = 0; this.falas.forEach(f => { f.v = -1; }); this.quadro(0); }
  termina() { this.c.nitidez(1); this.nome.visible = false; if (this.item) { this.item.t = this.item.alvo = 0; this.armario.poe(this.item); } this.armario.fecha(0); this.man.livre?.(); this.giro.rotation.y = .32; this.lado = 0; }
  troca(l) {
    if (this.lado === l) return; this.lado = l; this.sombra = null; const e = this.estudio, um = l === 1; this.nome.visible = this.armario.g.visible = e.movel.visible = um; this.giro.visible = e.manchas.visible = !um; um ? this.c.sombra(1.95, .55) : this.c.sombra(1.5);
  }
  quadro(dt) {
    const R = this.raiz, W = innerWidth, H = innerHeight, cam = this.c.camera, r = this.c.renderer, meta = this.fixo ?? R.scrollTop / Math.max(1, R.scrollHeight - R.clientHeight), antes = this.p;
    this.t = (this.t ?? 0) + dt; this.p += (meta - this.p) * (this.fixo !== undefined ? 1 : 1 - Math.exp(-7 * dt)); if (Math.abs(meta - this.p) < 1e-5) this.p = meta; if (!this.man.pronto) this.p = Math.min(this.p, CORTE - .004); const p = this.p, um = p < CORTE; this.troca(um ? 1 : 2);
    if (this.man.pronto && !this.aquece && um) { this.aquece = true; this.giro.visible = true; r.render(this.c.scene, cam); this.giro.visible = false; }   // prepara o manequim antes de precisar dele
    const K = um ? CENA1 : CENA2, v = n => curva(K, n, p), asp = W / H, alto = asp < 1, ox = alto || this.centro ? 0 : v('ox'), oy = alto && !this.centro ? v('oy') : 0;
    const d = Math.exp(curva(K.map(k => ({ p: k.p, d: Math.max(k.h, k.l / asp) })), 'd', p, Math.log)) / 2 / Math.tan(cam.fov * Math.PI / 360), a = v('a'), e = v('e'), x = v('x'), y = v('y'), z = v('z');
    cam.setViewOffset(W, H, -ox * W, oy * H, W, H); cam.position.set(x + d * Math.sin(a) * Math.cos(e), y + d * Math.sin(e), z + d * Math.cos(a) * Math.cos(e)); cam.lookAt(x, y, z);
    if (um) {
      this.armario.fecha(sua(faixa(p, .045, .19))); const q = faixa(p, .37, .475); if (this.item.t !== q) { this.item.t = this.item.alvo = q; this.armario.poe(this.item); }
    } else { this.giro.rotation.y = v('g'); this.man.mostra({ camisa: faixa(p, .685, .765), paleto: faixa(p, .775, .855), resto: p > .862 }); }
    if (p !== antes) { const s = um ? [sua(faixa(p, .045, .19)), this.item.t].join() : v('g').toFixed(4); if (s !== this.sombra) { this.sombra = s; r.shadowMap.needsUpdate = true; } }   // sombra so quando algo se mexe
    if (this.fixo === undefined) { if (Math.abs(p - antes) > 2e-5) { this.quieto = 0; this.lento = (this.lento ?? .017) * .94 + dt * .06; if (this.lento > 1 / 46) this.pesa = true; if (this.pesa) this.c.nitidez(.72); } else if ((this.quieto = (this.quieto ?? 0) + dt) > .22) this.c.nitidez(1); }
    for (const f of this.falas) { const s = f.de <= 0 ? 1 : faixa(p, f.de, f.de + .025), k = f.ate >= 1 ? 1 : 1 - faixa(p, f.ate - .025, f.ate), o = Math.min(s, k); if (o === f.v) continue; f.v = o; f.el.style.opacity = o; f.el.style.visibility = o < .01 ? 'hidden' : 'visible'; f.el.style.transform = `translateY(${((1 - s) * 26 - (1 - k) * 26).toFixed(1)}px)`; }
    if (+this.lupa.style.opacity > .01) { const D = this.lupa.offsetWidth, L = this.lx, t = this.t, ax = this.dedo ? this.dedo[0] : W * (.5 + .16 * Math.sin(t * .5)), ay = this.dedo ? this.dedo[1] : H * (.40 + .07 * Math.sin(t * .8)), q = 1 - Math.exp(-7 * dt); if (!L.x) { L.x = ax; L.y = ay; } L.x += (ax - L.x) * q; L.y += (ay - L.y) * q; this.lupa.style.left = L.x - D / 2 + 'px'; this.lupa.style.top = L.y - D / 2 + 'px'; }
  }
}
