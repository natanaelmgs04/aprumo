import * as THREE from 'three';
// estudio claro de fundo infinito: a roupa e a unica coisa em cena
export function montarCloset(scene) {
  const g = new THREE.Group();
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false,
    uniforms: { res: { value: new THREE.Vector2(1, 1) } },
    vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `uniform vec2 res;float r(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){vec2 u=gl_FragCoord.xy/res;float a=res.x/res.y;
      float luz=exp(-dot(vec2((u.x-.5)*min(a,1.5)*1.05,(u.y-.56)*1.25),vec2((u.x-.5)*min(a,1.5)*1.05,(u.y-.56)*1.25))*2.1);
      vec3 c=mix(vec3(.655,.630,.596),vec3(.965,.955,.938),luz);c+=(r(gl_FragCoord.xy)-.5)/200.;gl_FragColor=vec4(c,1.);}` }));
  fundo.renderOrder = -1; fundo.frustumCulled = false; fundo.onBeforeRender = (r, s, c, geo, m) => r.getDrawingBufferSize(m.uniforms.res.value); g.add(fundo);
  // sombra de contato larga e macia + sombra curta sob cada sapato
  const mancha = (n, f) => { const c = document.createElement('canvas'); c.width = c.height = n; f(c.getContext('2d'), n); return new THREE.CanvasTexture(c); };
  const macia = mancha(256, (x, n) => { const im = x.createImageData(n, n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const d = Math.hypot(i / n * 2 - 1, j / n * 2 - 1), a = Math.max(0, 1 - d); im.data[(j * n + i) * 4 + 3] = 255 * a * a * (3 - 2 * a); } x.putImageData(im, 0, 0); });
  const poe = (w, h, o, x = 0, z = 0, rot = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: macia, color: '#2a241e', transparent: true, opacity: o, depthWrite: false, toneMapped: false })); m.rotation.set(-Math.PI / 2, 0, rot); m.position.set(x, -.001, z); return m; };
  const manchas = new THREE.Group(), movel = poe(4.6, 2.4, .55); manchas.add(poe(1.9, 1.25, .34)); movel.visible = false; g.add(manchas, movel);
  const pes = new THREE.Group(); for (const l of [-1, 1]) pes.add(poe(.20, .42, .75, l * .135, .06, l * .16)); 
  scene.add(g); return { pes, manchas, movel };
}
