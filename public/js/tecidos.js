import * as THREE from 'three';
const guarda = {};
// textura de trama: altura -> normal; tudo desenhado aqui, em repeticao continua
function trama(tipo) {
  if (guarda[tipo]) return guarda[tipo];
  const n = 256, H = new Float32Array(n * n), rnd = (i => () => (i = (i * 16807) % 2147483647) / 2147483647)(7);
  const F = tipo === 'la' ? 32 : 64, fio = Array.from({ length: F * 2 }, () => .75 + rnd() * .5);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let h = 0;
    if (tipo === 'couro') h = .5;
    else {
      const p = n / F, i = Math.floor(x / p), j = Math.floor(y / p), u = (x / p) % 1, v = (y / p) % 1;
      const cima = tipo === 'la' ? ((i + j) % 4 < 2) : ((i + j) % 2 === 0);
      h = cima ? Math.sin(Math.PI * u) * fio[i] * (.75 + .25 * Math.sin(Math.PI * v)) : Math.sin(Math.PI * v) * fio[F + j] * (.75 + .25 * Math.sin(Math.PI * u)); h += (rnd() - .5) * .28;
    }
    H[y * n + x] = h;
  }
  if (tipo === 'couro') { // poros finos: celulas
    const pts = Array.from({ length: 520 }, () => [rnd() * n, rnd() * n]);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let a = 1e9, b = 1e9; for (const [px, py] of pts) { let dx = Math.abs(px - x), dy = Math.abs(py - y); dx = Math.min(dx, n - dx); dy = Math.min(dy, n - dy); const d = dx * dx + dy * dy; if (d < a) { b = a; a = d; } else if (d < b) b = d; } H[y * n + x] = Math.min(1, (Math.sqrt(b) - Math.sqrt(a)) / 3.5); }
  }
  const N = new Uint8Array(n * n * 4), C = new Uint8Array(n * n * 4), k = tipo === 'couro' ? .5 : 1.5, at = (x, y) => H[((y + n) % n) * n + (x + n) % n];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const v = new THREE.Vector3((at(x - 1, y) - at(x + 1, y)) * k, (at(x, y - 1) - at(x, y + 1)) * k, 1).normalize(), o = (y * n + x) * 4;
    N[o] = v.x * 127 + 128; N[o + 1] = v.y * 127 + 128; N[o + 2] = v.z * 127 + 128; N[o + 3] = 255;
    const c = tipo === 'la' ? 196 + at(x, y) * 56 : tipo === 'algodao' ? 226 + at(x, y) * 26 : 255; C[o] = C[o + 1] = C[o + 2] = Math.min(255, c); C[o + 3] = 255;
  }
  const faz = (d, cor) => { const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; if (cor) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
  return guarda[tipo] = { normal: faz(N), cor: faz(C, true) };
}
const base = {
  la: { roughness: .86, escala: 1 / .013, ns: .55, sheen: .45, sheenRoughness: .55, brilho: 1.25 },
  algodao: { roughness: .78, escala: 1 / .016, ns: .22, sheen: .1, sheenRoughness: .6, brilho: 1.04 },
  couro: { roughness: .30, escala: 1 / .035, ns: .10, clearcoat: .3, clearcoatRoughness: .16 }
};
// estampas na escala real do pano, em um azulejo repetido; r = quanto do fio de cor aparece
const branca = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); branca.needsUpdate = true;
function estampa(tipo) {
  if (tipo === 'liso') return { t: branca, lado: 1 }; if (guarda[tipo]) return guarda[tipo];
  const n = 512, D = new Uint8Array(n * n * 4), lado = { gales: .072, listra: .032, linhas: .044 }[tipo];
  // principe de gales de verdade: urdume e trama alternam 4+4 e 2+2 fios, em sarja 2/2
  const F = 128, fio = Array.from({ length: F }, (_, i) => i < 64 ? +(i % 8 < 4) : +(i % 4 < 2));
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let r = 0;
    if (tipo === 'gales') { const i = x >> 2, j = y >> 2; r = ((i + j) & 3) < 2 ? fio[i] : fio[j]; if ((i > 94 && i < 98) || (j > 94 && j < 98)) r = Math.min(1, r * .7 + .5); }
    else { const p = tipo === 'listra' ? 128 : 128, l = tipo === 'listra' ? 46 : 11, u = x % p; r = Math.min(1, Math.max(0, Math.min(u, l - u) + .5)); }
    const o = (y * n + x) * 4; D[o] = D[o + 1] = D[o + 2] = r * 255; D[o + 3] = 255;
  }
  const t = new THREE.DataTexture(D, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true;
  return guarda[tipo] = { t, lado };
}
// Uniformes comuns das pecas: sombra por combinacao, partes escondidas e a linha de luz ao vestir
export const novosUniformes = () => ({ uAO: { value: new THREE.Vector3(1, 0, 0) }, uOculto: { value: new THREE.Vector2() }, uCob: { value: new THREE.Vector4() }, uCorte: { value: 9 }, uSentido: { value: 0 } });
const VAR = 'uniform vec2 uOculto;uniform vec4 uCob;uniform vec3 uAO,uAcento;uniform float uCorte,uSentido,uLado,uQuanto;uniform sampler2D uPad;varying float vAlt;varying vec2 vOculto;\n';
export function comContato(m, forca = 1, fio = 0, esc = 1, u = novosUniformes(), pad = null) {
  m.vertexColors = true; m.userData.u = u; const e = estampa(pad?.tipo ?? 'liso');
  const prop = { uPad: { value: e.t }, uLado: { value: e.lado }, uQuanto: { value: pad && pad.tipo !== 'liso' ? 1 : 0 }, uAcento: { value: pad?.cor ?? new THREE.Color() } };
  m.customProgramCacheKey = () => `aprumo${forca}|${fio}|${esc}`;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u, prop);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv1;varying float vAlt;varying vec2 vOculto;').replace('#include <project_vertex>', '#include <project_vertex>\nvAlt=(modelMatrix*vec4(transformed,1.)).y;vOculto=vec2(uv1.x,1.-uv1.y);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + VAR + 'float az(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float rz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(az(i),az(i+vec2(1,0)),f.x),mix(az(i+vec2(0,1)),az(i+vec2(1,1)),f.x),f.y);}')
      .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif((vOculto.x*uOculto.x>.88&&uCob.y*(vAlt-uCob.x)>=0.)||(vOculto.y*uOculto.y>.98&&uCob.w*(vAlt-uCob.z)>=0.))discard;if(uSentido*(vAlt-uCorte)<0.)discard;')
      .replace('#include <map_fragment>', fio ? 'diffuseColor*=texture2D(map,vMapUv,.9);' : '#include <map_fragment>')
      .replace('#include <color_fragment>', fio ? `vec2 fz=vMapUv;diffuseColor.rgb=mix(diffuseColor.rgb,uAcento*texture2D(map,fz).rgb,texture2D(uPad,fz/${esc.toFixed(3)}/uLado).r*uQuanto);float mz=rz(fz*vec2(26.,2.2))*.4+rz(fz*vec2(2.2,26.)+7.)*.4+rz(fz*.9+3.)*.2;diffuseColor.rgb*=1.+${fio.toFixed(2)}*(mz-.5);` : '')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>' + (fio ? `\n{vec2 um=vMapUv/ESC;float hz=AMP*(rz(um*vec2(30.,19.))+.45*rz(um*vec2(58.,71.)+4.));vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);vec3 gr=sign(dt)*(dFdx(hz)*r1+dFdy(hz)*r2);normal=normalize(abs(dt)*normal-gr);}`.replace('ESC', esc.toFixed(3)).replace('AMP', fio > .2 ? '.0011' : '.0005') : ''))
      .replace('#include <aomap_fragment>', `float ao=mix(1.,clamp(pow(max(dot(vColor.rgb,uAO),0.),.62)*1.12,.0,1.),${forca.toFixed(2)});reflectedLight.indirectDiffuse*=ao;reflectedLight.indirectSpecular*=ao;reflectedLight.directDiffuse*=mix(1.,ao,.35);\n#if defined(USE_SHEEN)\nsheenSpecularIndirect*=ao;\n#endif\n#if defined(USE_CLEARCOAT)\nclearcoatSpecularIndirect*=ao;\n#endif`)
      .replace('#include <opaque_fragment>', 'if(uSentido!=0.){float dl=(vAlt-uCorte)/.012;outgoingLight+=vec3(1.5,1.32,1.05)*exp(-dl*dl);}\n#include <opaque_fragment>');
  };
  return m;
}
const luz = c => c.r * .3 + c.g * .59 + c.b * .11;
// tipo: la | algodao | couro
export function materialTecido(tipo, peca, u) {
  const b = base[tipo], t = trama(tipo), cor = new THREE.Color(peca.cor), cinza = luz(cor), clara = cinza > .2; if (tipo === 'la') cor.lerp(new THREE.Color(cinza, cinza, cinza), clara ? .06 : .22);
  const rep = x => { const c = x.clone(); c.repeat.setScalar(b.escala); c.needsUpdate = true; return c; };
  let pad = null; if (peca.estampa && peca.estampa !== 'liso') { const ac = new THREE.Color(peca.acento); if (peca.estampa === 'gales') { pad = { tipo: 'gales', cor: cor.clone().multiplyScalar(1.45).lerp(ac, .22) }; cor.multiplyScalar(.52); } else pad = { tipo: peca.estampa, cor: ac }; }
  if (tipo === 'couro' && cinza > .02) cor.multiplyScalar(.62);
  const m = new THREE.MeshPhysicalMaterial({ color: cor, roughness: b.roughness, normalMap: rep(t.normal), map: rep(t.cor), normalScale: new THREE.Vector2(1, 1).multiplyScalar(b.ns * (clara && tipo === 'la' ? .55 : 1)), side: THREE.DoubleSide });
  if (b.sheen) { m.sheen = b.sheen * (clara ? .5 : 1); m.sheenRoughness = b.sheenRoughness; m.sheenColor = cor.clone().lerp(new THREE.Color('#9a9da6'), clara ? .15 : .42); m.color.multiplyScalar(clara ? 1.04 : b.brilho); if (peca.tom === 'preto') m.sheen = .22; }
  if (b.clearcoat) { m.specularIntensity = .55; m.envMapIntensity = .5; m.clearcoat = b.clearcoat; m.clearcoatRoughness = b.clearcoatRoughness; }
  return comContato(m, 1, tipo === 'la' ? (clara ? .28 : .55) : tipo === 'algodao' ? .05 : 0, b.escala, u, pad);
}
const simples = { furo: ['#050505', .9], forro: ['#1a1613', .85], meia: ['#141a2b', .95], metal: ['#c9c6c0', .22, 1] };
export function materialDetalhe(nome, peca, u) {
  const c0 = new THREE.Color(peca.cor), l = luz(c0), tom = k => '#' + c0.clone().multiplyScalar(k).getHexString();
  const [c, r, mt = 0] = simples[nome] ?? { chifre: [peca.botao, .35], madreperola: [l < .1 ? '#1b1b1d' : '#e9e6dc', .22], sola: [peca.sola, .55], linha: [l > .8 ? '#e9e8e4' : l < .05 ? '#34343a' : tom(l > .5 ? .92 : 1.25), .8], linhala: [l < .02 ? '#08080a' : tom(.55), .9], linhacouro: [l < .02 ? '#1b1b1d' : tom(1.6), .6] }[nome] ?? ['#888', .6];
  const m = new THREE.MeshPhysicalMaterial({ color: c, roughness: r, metalness: mt, side: THREE.DoubleSide }); if (nome === 'forro' && peca.colete) { m.sheen = .5; m.sheenRoughness = .35; m.roughness = .5; m.color.set('#121214'); }
  return comContato(m, nome.startsWith('linha') ? .1 : 1, 0, 1, u);
}
