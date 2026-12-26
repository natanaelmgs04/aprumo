import * as THREE from 'three';
export function criarCena(canvas, op = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: !!op.alpha, powerPreference: 'high-performance' });
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(24, 1, .05, 40);
  // luz de estudio: caixas de luz viram o ambiente refletido
  const est = new THREE.Scene(); est.background = new THREE.Color(.50, .498, .492);
  const caixa = (w, h, x, y, z, i, c = 0xffffff) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 1, 0); est.add(m); };
  caixa(4.5, 5, -4.5, 3, 3.4, 4.2, 0xffffff); caixa(3, 5, 5, 2.2, 2, 2.4, 0xf1f4ff); caixa(1, 4, -3.6, 2, -4, 5); caixa(1, 4, 3.6, 2.4, -4, 5); caixa(6, 6, 0, 6, 0, 1.6);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshBasicMaterial({ color: new THREE.Color(.31, .305, .295) })); chao.rotation.x = -Math.PI / 2; chao.position.y = -.5; est.add(chao);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(est, .02, .1, 60).texture; scene.environmentIntensity = .70; pm.dispose();
  const sol = new THREE.DirectionalLight(0xffffff, 3.3); sol.position.set(-4.0, 3.5, 2.3); sol.target.position.set(0, .9, 0); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -1.5, right: 1.5, top: 1.5, bottom: -1.5, near: 1, far: 11 }); sol.shadow.radius = 5; sol.shadow.bias = -.0004; sol.shadow.normalBias = .006; scene.add(sol, sol.target);
  const contra = new THREE.DirectionalLight(0xeef3ff, 2.2); contra.position.set(3, 2.6, -3); scene.add(contra);
  let quadro = null, depois = null, id = 0, antes = 0; const fps = { valor: 0, n: 0, t: 0 };
  function medir() {
    const w = canvas.clientWidth, h = canvas.clientHeight, dpr = Math.min(devicePixelRatio, w < 700 ? 2 : 1.5);
    renderer.setPixelRatio(dpr); renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  // menos pontos enquanto a camera anda, todos quando ela para
  let nit = 1; const nitidez = k => { if (k === nit) return; nit = k; renderer.setPixelRatio(Math.min(devicePixelRatio, canvas.clientWidth < 700 ? 2 : 1.5) * k); renderer.shadowMap.needsUpdate = true; };
  addEventListener('resize', () => { nit = 1; medir(); }); medir();
  const passo = t => { id = requestAnimationFrame(passo); const dt = Math.min((t - antes) / 1000, .05); antes = t; fps.n++; if (t - fps.t > 1000) { fps.valor = Math.round(fps.n * 1000 / (t - fps.t)); fps.n = 0; fps.t = t; } quadro?.(dt); renderer.render(scene, camera); depois?.(dt); };
  const parar = () => { cancelAnimationFrame(id); id = 0; }, iniciar = f => { if (f) quadro = f; if (!id) { antes = fps.t = performance.now(); fps.n = 0; id = requestAnimationFrame(passo); } };
  document.addEventListener('visibilitychange', () => document.hidden ? parar() : iniciar());
  const sombra = (r, forte = 1) => { sol.shadow.intensity = forte; Object.assign(sol.shadow.camera, { left: -r, right: r, top: r, bottom: -r }); sol.shadow.camera.updateProjectionMatrix(); renderer.shadowMap.needsUpdate = true; };
  return { nitidez, sombra, scene, camera, renderer, iniciar, parar, fps, medir, depois: f => { depois = f; } };
}
