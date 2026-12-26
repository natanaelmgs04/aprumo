// o closet do 3D Builds com as roupas de verdade penduradas; tocar numa peca tira o cabide do varao
import * as THREE from 'three'; import { solido, acessorio, acertaHora } from './solidos.js'; import { abre, modeloDe, pinta3d } from './vestir.js';
const G = Math.PI / 180, sua = q => q * q * (3 - 2 * q);
export class Armario {
  constructor(renderer) { this.r = renderer; this.g = new THREE.Group(); this.g.visible = false; this.itens = []; this.porta = 0; this.alvoPorta = 0; this.sel = null; }
  async montar(cat, parte = () => { }) {
    const c = this.c = await solido('closet'); this.g.add(c); c.position.z = -.31;
    const raiz = c.children[0], junta = (nomes, x, y, ang) => { const p = new THREE.Group(); p.position.set(x, y, 0); raiz.add(p); raiz.updateMatrixWorld(true); for (const o of [...raiz.children]) if (nomes.test(o.name)) { p.attach(o); } p.userData.a = ang; return p; };
    raiz.traverse(o => { o.castShadow = false; });                                  // o movel nao escurece as proprias roupas
    this.esq = junta(/^door_left/, -1185, -612, -105 * G); this.dir = junta(/^door_right/, 372, -612, 90 * G); this.fecha(0);
    const [ct, cc, band] = await Promise.all([solido('cabide_terno'), solido('cabide_camisa'), solido('bandeja')]);
    band.position.set(.785, .976, .33); c.add(band);
    const [rel, ab] = await Promise.all([acessorio('relogio'), acessorio('abotoadura')]); acertaHora(rel); this.rel = rel; rel.position.set(-.05, .0611, 0); band.add(rel); const par = this.ab = new THREE.Group(); for (const x of [.039, .077]) { const q = ab.clone(true); q.position.set(x, .04105, 0); par.add(q); } band.add(par);
    const pendura = async (aba, p, x, cab, leve, k) => {
      const it = new THREE.Group(), base = new THREE.Vector3(x / 1000, 1.930 - .07425, .310); const cb = cab.clone(true); it.add(cb);
      // so a madeira se ajusta ao ombro da roupa; o gancho fica como foi modelado, para abracar o tubo
      const [mx, my, mz] = aba === 'ternos' ? [.70, .40, 1.3] : [.94, .8, 1.25]; cb.traverse(q => { if (q.name === 'wood' || q.name === 'bar') { q.scale.set(mx, my, mz); q.position.z = -16 * (mz - 1); } });
      it.position.copy(base); it.rotation.y = -Math.PI / 2; c.add(it);
      const o = pinta3d((await abre(leve)).clone(true), k, p); o.position.set(0, aba === 'ternos' ? -1.448 : -1.464, -.03);   /* a gola para 1 cm abaixo do tubo */ it.add(o); const alvo = new THREE.Mesh(new THREE.BoxGeometry(.52, .95, .10), new THREE.MeshBasicMaterial({ visible: false })); alvo.position.y = -.36; it.add(alvo);
      alvo.userData.item = { aba, p, it, o, base, t: 0, alvo: 0 }; this.itens.push(alvo.userData.item); this.alvos.push(alvo);
    };
    this.alvos = []; await Promise.all(cat.ternos.map((t, i) => pendura('ternos', t, -1090 + i * 90, ct, 'leve-paleto', 'paleto')));
    await Promise.all(cat.camisas.map((t, i) => pendura('camisas', t, -330 + i * 70, cc, 'leve-' + modeloDe('camisa', t), 'camisa')));
    for (const [i, p] of cat.sapatos.entries()) {
      const it = new THREE.Group(), base = new THREE.Vector3(-.78 + i * .52, .411, .34); it.position.copy(base); c.add(it); const o = pinta3d((await abre('leve-loafer')).clone(true), 'sapato', p); o.scale.x = .8; it.add(o);
      const alvo = new THREE.Mesh(new THREE.BoxGeometry(.36, .22, .34), new THREE.MeshBasicMaterial({ visible: false })); alvo.position.y = .08; it.add(alvo); alvo.userData.item = { aba: 'sapatos', p, it, o, base, t: 0, alvo: 0 }; this.itens.push(alvo.userData.item); this.alvos.push(alvo);
    }
    for (const [i, p] of (cat.acessorios ?? []).entries()) { const o = p.tipo === 'relogio' ? rel : par, alvo = new THREE.Mesh(new THREE.BoxGeometry(.10, .09, .13), new THREE.MeshBasicMaterial({ visible: false })); alvo.position.set(p.tipo === 'relogio' ? -.05 : .058, .05, 0); band.add(alvo); alvo.userData.item = { aba: 'acessorios', p, o, t: 0, alvo: 0 }; this.itens.push(alvo.userData.item); this.alvos.push(alvo); }
    this.itens.sort((a, b) => ['ternos', 'camisas', 'sapatos', 'acessorios'].indexOf(a.aba) - ['ternos', 'camisas', 'sapatos', 'acessorios'].indexOf(b.aba)); this.pronto = true;
  }
  fecha(q) { this.esq.rotation.z = this.esq.userData.a * (q - 1); this.dir.rotation.z = this.dir.userData.a * (q - 1); }   // exportado aberto: 1 = aberto, 0 = fechado
  /** a peca que esta no corpo sai do varao; o cabide vazio fica */
  usando(look) { for (const i of this.itens) i.o.visible = i === this.sel || !Object.values(look).includes(i.p.id); this.muda = true; }
  toca(ray) { const h = ray.intersectObjects(this.alvos ?? [], false).filter(x => x.object.userData.item !== this.sel || true)[0]; return h?.object.userData.item ?? null; }
  escolhe(i) { if (this.sel) this.sel.alvo = 0; this.sel = i; if (i) { i.alvo = 1; i.o.visible = true; } }
  quadro(dt, calmo) {
    const p0 = this.porta; this.porta = calmo ? this.alvoPorta : this.porta + Math.sign(this.alvoPorta - this.porta) * Math.min(Math.abs(this.alvoPorta - this.porta), dt / 1.5); if (p0 !== this.porta) { this.fecha(sua(this.porta)); this.muda = true; }
    for (const i of this.itens) {
      if (Math.abs(i.alvo - i.t) < .0005) { if (i.t === i.alvo) continue; i.t = i.alvo; } else i.t += (i.alvo - i.t) * (calmo ? 1 : 1 - Math.exp(-6 * dt)); this.poe(i);
    }
    if (this.muda) { this.r.shadowMap.needsUpdate = true; this.muda = false; }
  }
  /** posicao da peca no caminho entre o varao (0) e a frente do closet (1) */
  poe(i) {
      this.muda = true; const q = i.t;
      if (i.aba === 'acessorios') { i.o.position.y = (i.p.tipo === 'relogio' ? .0611 : 0) + .05 * q; return; }
      if (i.aba === 'sapatos') { i.it.position.set(i.base.x + (-.40 - i.base.x) * q, i.base.y + .18 * q, i.base.z + .62 * q); i.it.rotation.y = .6 * q; return; }
      // primeiro sai reto do varao, depois vira de frente
      const s = Math.min(1, q * 1.5), v = sua(Math.max(0, (q - .25) / .75)); i.it.position.set(i.base.x + (-.40 - i.base.x) * v, i.base.y - .10 * v, i.base.z + .62 * s); i.it.rotation.y = -Math.PI / 2 * (1 - v);
  }
}
