import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { acessorio, acertaHora } from './solidos.js'; import { materialTecido, materialDetalhe, novosUniformes } from './tecidos.js';
const gl = new GLTFLoader(), cache = new Map();
export const abre = n => { if (!cache.has(n)) cache.set(n, gl.loadAsync(`modelos/${n}.glb`).then(g => g.scene, e => { cache.delete(n); throw new Error('a peça ' + n.split('-')[0], { cause: e }); })); return cache.get(n); };
const PANO = { paleto: 'la', calca: 'la', colete: 'la', camisa: 'algodao', sapato: 'couro' };
export const modeloDe = (parte, p) => parte === 'camisa' ? `camisa-${p.gola}-${p.punho}` : parte === 'sapato' ? 'loafer' : parte;
export async function montarPeca(parte, p) {
  const o = (await abre(modeloDe(parte, p))).clone(true), u = novosUniformes(), m = {}; o.updateMatrixWorld(true);
  o.traverse(x => { if (x.isMesh) { const n = x.material.name.split('.')[0]; x.material = m[n] ??= n === PANO[parte] ? materialTecido(n, p, u) : materialDetalhe(n, p, u); x.castShadow = x.receiveShadow = true; if (n === 'metal') x.visible = false; } });
  const b = new THREE.Box3().setFromObject(o); o.userData = { u, m, parte, id: p.id, topo: b.max.y + .03, base: b.min.y - .03 }; return o;
}
/** veste uma copia leve com o mesmo tecido, para o cabideiro */
export function pinta3d(o, parte, p) {
  const u = novosUniformes(), m = {}; u.uAO.value.set(0, 1, 0); if (parte === 'paleto') u.uAO.value.set(1, 0, 0);
  o.traverse(x => { if (x.isMesh) { const n = x.material.name.split('.')[0]; x.material = m[n] ??= n === PANO[parte] ? materialTecido(n, p, u) : materialDetalhe(n, p, u); if (n === 'metal' || n === 'meia') x.visible = false; x.castShadow = x.receiveShadow = true; const c = x.geometry.attributes.color; if (c && !x.geometry.userData.solta) { x.geometry.userData.solta = true; const v = c.normalized ? c.array.constructor === Uint16Array ? 65535 : 255 : 1; for (let i = 0; i < c.array.length; i++) c.array[i] = v * .5 + c.array[i] * .5; c.needsUpdate = true; } } }); return o;   // no cabide nao ha corpo nem calca fazendo sombra
}
const solta = o => { o.removeFromParent(); Object.values(o.userData.m).forEach(m => { m.map?.dispose(); m.normalMap?.dispose(); m.dispose(); }); };
// o manequim some so onde a roupa cobre
const faixa = { value: new THREE.Vector4(-9, 9, 0, 0) };   // [mostra y de, ate, esconde bracos, -]
function pele() {
  const m = new THREE.MeshPhysicalMaterial({ color: '#d6d3ce', roughness: .72, sheen: .2, sheenRoughness: .8, sheenColor: new THREE.Color('#fff') }), t = m.clone();
  t.onBeforeCompile = s => { s.uniforms.uF = faixa; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vL;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvL=position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vL;uniform vec4 uF;').replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nbool br=abs(vL.x)>.200+.10*max(0.,.95-vL.y);if(br?(uF.z>.5||vL.y>uF.y):(vL.y<uF.x||vL.y>uF.y))discard;'); };
  return { m, t };
}
export class Manequim {
  constructor(giro, renderer) { this.g = giro; this.r = renderer; this.em = {}; this.look = {}; this.saindo = []; this.t = 0; this.vez = {}; }
  async corpo() { const c = await abre('corpo'), p = pele(); this.c = c; c.traverse(o => { if (o.isMesh) { const n = o.name + o.parent.name; o.material = /tronco/.test(n) ? p.t : p.m; o.castShadow = o.receiveShadow = true; if (/pes/.test(n)) this.pes = o; if (/tronco/.test(n)) this.tronco = o; } }); this.g.add(c); }
  /** troca o look; anima = a peca veste de cima para baixo com a linha de luz */
  async vestir(look, indice, anima = true) {
    const mudou = ['calca', 'camisa', 'colete', 'paleto', 'sapato'].filter(k => (look[k] ?? null) !== (this.look[k] ?? null)); this.look = { ...look }; this.enfeita(look, anima).catch(e => console.error(e)); if (!mudou.length) return;
    const vez = Object.fromEntries(mudou.map(k => [k, this.vez[k] = (this.vez[k] ?? 0) + 1]));
    const novas = await Promise.all(mudou.map(k => look[k] ? montarPeca(k, indice[look[k]]) : null)); let i = 0;
    mudou.forEach((k, j) => {
      if (this.vez[k] !== vez[k]) { if (novas[j]) solta(novas[j]); return; }           // ja escolheram outra peca enquanto esta carregava
      const n = novas[j], v = this.em[k]; this.saindo = this.saindo.filter(s => s.o.userData.parte !== k || (solta(s.o), false));
      const ini = this.t + .11 * i++; delete this.em[k]; if (v) { if (anima) { v.userData.u.uSentido.value = -1; this.saindo.push({ o: v, ini, topo: Math.max(v.userData.topo, n?.userData.topo ?? 0), base: v.userData.base }); } else solta(v); }
      if (n) { this.em[k] = n; if (anima) { n.userData.u.uSentido.value = 1; n.userData.u.uCorte.value = 9; n.userData.anim = { ini, topo: Math.max(n.userData.topo, v?.userData.topo ?? 0), base: n.userData.base }; } this.g.add(n); }
    });
    this.arruma(!anima);
  }
  /** relogio no pulso esquerdo e abotoaduras na casa do punho, nos pontos medidos no corpo e na camisa */
  async enfeita(look, anima) {
    if (!this.ac) this.ac = (async () => {
      const [P, r, a] = await Promise.all([fetch('modelos/pontos.json').then(x => x.json()), acessorio('relogio', '_pulso'), acessorio('abotoadura')]), v = x => new THREE.Vector3(...x), poe = (g, p, z, x) => { const y = new THREE.Vector3().crossVectors(z, x).normalize(), f = new THREE.Group(); x = new THREE.Vector3().crossVectors(y, z); f.position.copy(p); f.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); g.rotation.x = Math.PI / 2; f.add(g); f.visible = false; f.userData = { p: p.clone(), n: z, t: 0 }; this.g.add(f); return f; };
      const eixo = v(P.eixo), rel = poe(r, v(P.pulso).addScaledVector(eixo, .010).addScaledVector(v(P.fora), .0185), v(P.fora), eixo); rel.scale.setScalar(.92); acertaHora(r); this.hora = r;
      return { relogio: [rel], abotoadura: P.punho.map((q, i) => poe(i ? a.clone(true) : a, v(q.p), v(q.n), new THREE.Vector3(0, 1, 0))) };
    })();
    const ac = this.enf = await this.ac; for (const k of ['relogio', 'abotoadura']) for (const f of ac[k]) { const quer = !!this.look[k]; if (quer !== (f.userData.quer ?? false)) { f.userData.quer = quer; if (!anima) f.userData.t = quer ? 1 : 0; f.userData.mexe = true; } }
  }
  /** a rolagem da abertura decide quanto de cada peca ja vestiu (0 a 1) */
  mostra(q) {
    const e = this.em, chave = [q.camisa, q.paleto, q.resto].join(); if (this.chave === chave || !e.camisa || !e.paleto) return; this.chave = chave;
    for (const k of ['camisa', 'paleto']) { const o = e[k], d = o.userData; o.visible = q[k] > 0; if (q[k] < 1) { d.anim = { manual: q[k], ini: 0, topo: d.topo, base: d.base }; d.u.uSentido.value = 1; } else { delete d.anim; d.u.uSentido.value = 0; } }
    const ao = q.paleto > .5 ? [1, 0, 0] : [0, 1, 0]; this.aoAlvo = { ...this.aoAlvo, camisa: ao, calca: ao }; const d = e.camisa.userData; this.pes.visible = false; this.tronco.visible = q.camisa < 1; faixa.value.set(.985, q.camisa > 0 ? d.topo + (d.base - d.topo) * q.camisa + .01 : 9, q.camisa > .93 ? 1 : 0, 0);
    if (this.enf) for (const l of Object.values(this.enf)) for (const f of l) if (f.userData.quer !== q.resto) { f.userData.quer = q.resto; f.userData.mexe = true; }
    this.r.shadowMap.needsUpdate = true;
  }
  livre() { this.chave = null; for (const o of Object.values(this.em)) { o.visible = true; if (o.userData.anim?.manual !== undefined) { delete o.userData.anim; o.userData.u.uSentido.value = 0; } } this.arruma(true); }
  get ocupado() { return this.saindo.length > 0 || Object.values(this.em).some(o => o.userData.anim); }
  arruma(ja) {                                                      // sombras, partes escondidas e pele para a combinacao atual
    const e = this.em, parado = !this.ocupado; this.aoAlvo = { camisa: e.paleto ? [1, 0, 0] : e.colete ? [0, 0, 1] : [0, 1, 0], calca: e.paleto ? [1, 0, 0] : e.colete ? [0, 0, 1] : [0, 1, 0], colete: e.paleto ? [1, 0, 0] : [0, 1, 0], sapato: e.calca ? [1, 0, 0] : [0, 1, 0], paleto: [1, 0, 0] };
    for (const [k, o] of Object.entries(e)) { const u = o.userData.u; if (ja || !o.userData.visto) { u.uAO.value.fromArray(this.aoAlvo[k]); o.userData.visto = true; } }
    if (!this.c) return; const cal = parado && e.calca, cam = parado && e.camisa; if (parado || ja) { this.pes.visible = !e.sapato; faixa.value.set(cal ? .985 : -9, cam ? .92 : 9, cam || (parado && e.paleto) ? 1 : 0, 0); this.tronco.visible = !(cal && cam); } else { this.tronco.visible = true; faixa.value.set(Math.min(faixa.value.x, cal ? .985 : -9), 9, faixa.value.z, 0); if (!e.sapato) this.pes.visible = true; }
    this.r.shadowMap.needsUpdate = true;
  }
  quadro(dt) {
    if (this.enf) for (const l of Object.values(this.enf)) for (const f of l) { const d = f.userData; if (!d.mexe) continue; d.t += Math.sign((d.quer ? 1 : 0) - d.t) * Math.min(Math.abs((d.quer ? 1 : 0) - d.t), dt / .7); const q = d.t * d.t * (3 - 2 * d.t); f.visible = d.t > 0; f.position.copy(d.p).addScaledVector(d.n, .07 * (1 - q)); f.scale.setScalar((l === this.enf.relogio ? .92 : 1) * (.4 + .6 * q)); if (d.t === (d.quer ? 1 : 0)) d.mexe = false; this.r.shadowMap.needsUpdate = true; }
    this.t += dt; const D = .85, f = (a, t) => { if (a.manual !== undefined) return a.manual; const q = Math.min(1, Math.max(0, (t - a.ini) / D)); return q * q * (3 - 2 * q); }; let fim = false;
    this.saindo = this.saindo.filter(s => { const q = f(s, this.t); s.o.userData.u.uCorte.value = s.topo + (Math.min(s.base, s.topo) - s.topo) * q; if (q < 1) return true; solta(s.o); return !(fim = true); });
    for (const o of Object.values(this.em)) { const a = o.userData.anim, u = o.userData.u; if (a) { const q = f(a, this.t); u.uCorte.value = a.topo + (a.base - a.topo) * q; if (q >= 1) { delete o.userData.anim; u.uSentido.value = 0; fim = true; } } if (this.aoAlvo) { const k = 1 - Math.exp(-6 * dt), v = u.uAO.value, t = this.aoAlvo[o.userData.parte]; v.set(v.x + (t[0] - v.x) * k, v.y + (t[1] - v.y) * k, v.z + (t[2] - v.z) * k); } }
    // o que esta por baixo so aparece onde a peca de cima ainda nao chegou (ou ja saiu)
    const cob = ['colete', 'paleto'].map(k => { const n = this.em[k], v = this.saindo.find(s => s.o.userData.parte === k)?.o; if (n && (v || !n.userData.anim)) return [1, 0, 0]; const o = n ?? v; return o ? [1, o.userData.u.uCorte.value, n ? 1 : -1] : [0, 0, 0]; });
    for (const o of [...Object.values(this.em), ...this.saindo.map(s => s.o)]) { const u = o.userData.u; u.uOculto.value.set(cob[0][0], cob[1][0]); u.uCob.value.set(cob[0][1], cob[0][2], cob[1][1], cob[1][2]); }
    if (fim) this.arruma(false);
  }
}
