// objetos solidos modelados no 3D Builds (closet, cabides, bandeja, relogio e abotoaduras): recebem aqui o acabamento de verdade
import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const gl = new GLTFLoader(), cache = new Map();
const abre = n => { if (!cache.has(n)) cache.set(n, gl.loadAsync(`solidos/${n}.glb`).then(g => g.scene, e => { cache.delete(n); throw new Error('o ' + n.split('_')[0], { cause: e }); })); return cache.get(n); };
const RUIDO = `float az3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float rz3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(az3(i),az3(i+vec3(1,0,0)),f.x),mix(az3(i+vec3(0,1,0)),az3(i+vec3(1,1,0)),f.x),f.y),mix(mix(az3(i+vec3(0,0,1)),az3(i+vec3(1,0,1)),f.x),mix(az3(i+vec3(0,1,1)),az3(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
function textura(m, chave, glsl) {
  m.customProgramCacheKey = () => 'solido' + chave;
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;\n' + RUIDO).replace('#include <color_fragment>', '#include <color_fragment>\n' + glsl);
  }; return m;
}
const F = (cor, r, mt = 0, mais = {}) => new THREE.MeshPhysicalMaterial({ color: cor, roughness: r, metalness: mt, ...mais });
// veio da madeira ao longo do maior lado da peca; no closet, o fundo escurece como num armario de verdade
const madeira = (cor, eixo, fundo) => textura(F(cor, .56, 0, { envMapIntensity: .85 }), 'madeira' + eixo + fundo, `{vec3 q=vO*${['vec3(.0035,.075,.075)', 'vec3(.075,.0035,.075)', 'vec3(.075,.075,.0035)'][eixo]};float v=rz3(q+rz3(q*.35)*2.2)*.55+rz3(q*vec3(2.9))*.3+rz3(vO*${['vec3(.02,.9,.9)', 'vec3(.9,.02,.9)', 'vec3(.9,.9,.02)'][eixo]})*.15;diffuseColor.rgb*=mix(vec3(.80,.74,.66),vec3(1.12,1.10,1.06),v);${fundo ? 'diffuseColor.rgb*=mix(.72,1.,smoothstep(20.,-480.,vO.y));' : ''}}`);
const pedra = cor => textura(F(cor, .62), 'pedra', '{float v=rz3(vO*vec3(.004,.004,.05)+rz3(vO*.012)*1.6);float p=smoothstep(.66,.8,rz3(vO*vec3(.05,.05,.16)));diffuseColor.rgb*=mix(.90,1.05,v);diffuseColor.rgb*=1.-.16*p*step(.5,v);}');
function acabamento(nome, mat, cor, eixo, qual) {
  if (/Glass/.test(mat)) return F('#f2f8f7', .03, 0, { transparent: true, opacity: .13, depthWrite: false, envMapIntensity: 1.5, side: THREE.DoubleSide });
  if (/Sapphire/.test(mat)) return F('#ffffff', .02, 0, { transparent: true, opacity: .07, depthWrite: false, envMapIntensity: 1.2 });
  if (/Travertine/.test(mat)) return pedra(cor); if (/Oak/.test(mat)) return madeira(cor, eixo, qual === 'closet' && /carcass|back/.test(nome));
  if (nome === 'dial') return F('#f1ece0', .32, .05, { clearcoat: .4, clearcoatRoughness: .2 });
  if (/brass/.test(mat)) return F('#c2a06a', .27, 1); if (/stainless/.test(mat)) return F('#d3d5d8', .15, 1);
  if (/steel/.test(mat)) return F('#1f3a70', .24, .85); if (/Enamel/.test(mat)) return F('#14264a', .22, 0, { clearcoat: 1, clearcoatRoughness: .05 });
  if (/Leather/.test(mat)) return textura(F('#4a2c1d', .5, 0, { clearcoat: .15, clearcoatRoughness: .5 }), 'pele', 'diffuseColor.rgb*=.82+.36*rz3(vO*2.6)*rz3(vO*.7+3.)*1.7;');
  if (/Suede/.test(mat)) return F(cor, .95, 0, { sheen: .6, sheenRoughness: .6, sheenColor: new THREE.Color('#fff6e6') }); return F(cor, .7);
}
const mats = new Map();
/** devolve o objeto em metros, com Y para cima e a frente em +Z */
export async function solido(nome) {
  const o = (await abre(nome)).clone(true), g = new THREE.Group();
  o.traverse(x => {
    if (!x.isMesh) return; const m0 = x.userData.m0 ?? x.material, k = nome + '|' + (x.name || x.parent.name) + '|' + m0.name; x.userData.m0 = null;
    if (!mats.has(k)) { x.geometry.computeBoundingBox(); const s = x.geometry.boundingBox.getSize(new THREE.Vector3()), e = s.x >= s.y && s.x >= s.z ? 0 : s.y >= s.z ? 1 : 2; mats.set(k, acabamento(x.name, m0.name, m0.color, nome === 'closet' && /carcass|back/.test(x.name) ? 2 : e, nome)); }
    x.material = mats.get(k); x.castShadow = x.receiveShadow = !x.material.transparent; delete x.userData.m0;
  });
  o.rotation.x = -Math.PI / 2; o.scale.setScalar(.001); g.add(o); g.userData.peca = n => o.getObjectByName(n); return g;
}
export async function acessorio(tipo, onde = '') {
  if (tipo === 'relogio') { const g = await solido('relogio' + onde); g.add(await solido('relogio_cristal')); return g; }
  return solido('abotoadura');
}
/** acerta os ponteiros para a hora do computador */
export function acertaHora(g, d = new Date()) {
  const h = g.userData.peca('hour'), m = g.userData.peca('minute'); if (!h || !m) return; const G = Math.PI / 180, min = d.getMinutes() + d.getSeconds() / 60, hr = d.getHours() % 12 + min / 60;
  m.rotation.z = (-min * 6 + 54) * G; h.rotation.z = (-hr * 30 - 55.5) * G;
}
