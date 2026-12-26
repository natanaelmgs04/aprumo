import * as THREE from 'three';
// Vidro liquido: cada elemento [data-vidro] vira uma lente que refrata a cena de verdade, em qualquer navegador
const VERT = 'uniform vec4 uR;uniform vec2 uTela;varying vec2 vP;void main(){vec2 m=uR.zw*.5+34.;vP=position.xy*2.*m;vec2 c=(uR.xy+vP)/uTela*2.-1.;gl_Position=vec4(c.x,-c.y,0.,1.);}';
const FRAG = `precision highp float;uniform sampler2D uCena;uniform vec4 uR;uniform vec2 uTela,uLuz;uniform float uRaio,uBorda,uForca,uFosco,uBranco,uOp,uLente,uZoom;varying vec2 vP;
float sd(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return min(max(q.x,q.y),0.)+length(max(q,0.))-r;}
vec3 le(vec2 px,float l){return textureLod(uCena,vec2(px.x,uTela.y-px.y)/uTela,l).rgb;}
vec3 fosco(vec2 p,float l){if(l<.6)return le(p,l);float e=exp2(l)*.62/DPR;return(le(p,l)*2.+le(p+vec2(e,e*.4),l)+le(p+vec2(-e*.4,e),l)+le(p+vec2(-e,-e*.4),l)+le(p+vec2(e*.4,-e),l))/6.;}
void main(){vec2 h=uR.zw*.5;float r=min(uRaio,min(h.x,h.y));float d=sd(vP,h,r);
 if(d>0.){float s=sd(vP-vec2(0.,7.),h,r);float a=(.12*exp(-max(s,0.)*max(s,0.)/260.)+.07*exp(-d*d/10.))*(1.-smoothstep(24.,34.,d));gl_FragColor=vec4(.20,.16,.12,a*uOp);if(d>1.)return;}
 float q=.75;vec2 n=vec2(sd(vP+vec2(q,0.),h,r)-sd(vP-vec2(q,0.),h,r),sd(vP+vec2(0.,q),h,r)-sd(vP-vec2(0.,q),h,r));n/=length(n)+1e-4;
 float e=max(-d,0.),b=min(uBorda,min(h.x,h.y));float t=1.-clamp(e/b,0.,1.);float cur=t*t*(1.6-.6*t);
 vec2 c=uR.xy;vec2 base=c+vP*uZoom;vec2 dl=-n*cur*uForca;float l=mix(uFosco,uFosco*.35,smoothstep(.15,.95,t));
 vec3 k=vec3(fosco(base+dl*.90,l).r,fosco(base+dl,l).g,fosco(base+dl*1.12,l).b);
 float y=dot(k,vec3(.3,.59,.11));k=mix(vec3(y),k,1.28);
 float br0=mix(uBranco,max(uBranco,.66),smoothstep(.62,.12,y)*(1.-uLente));float br=mix(br0,br0*.45,smoothstep(.2,1.,t));k=mix(k,vec3(1.,.995,.985),br);
 vec2 L=normalize(uLuz-(c+vP)*vec2(1.,1.)+vec2(.01));float f=dot(n,L);float aro=smoothstep(1.6,.2,abs(e-.9));
 k+=aro*(.05+.90*pow(max(f,0.),2.2)+.50*pow(max(-f,0.),3.5));k+=vec3(1.)*.13*t*t*t*max(f,0.);k-=vec3(.10)*t*t*max(-f,0.)*(1.-aro);
 k+=.05*uLente*smoothstep(h.y,-h.y,vP.y);
 float a=smoothstep(.7,-.7,d);gl_FragColor=vec4(k,a*uOp);}`;
const TIPOS = { painel: { borda: 24, forca: 34, fosco: 4.4, branco: .54 }, barra: { borda: 22, forca: 40, fosco: 3.1, branco: .36 }, lente: { borda: 20, forca: 26, fosco: 0, branco: .20, lente: 1, zoom: .9 }, lupa: { borda: 46, forca: 58, fosco: 0, branco: .03, lente: 1, zoom: .56 }, folha: { borda: 26, forca: 34, fosco: 5, branco: .72 } };
export class Vidro {
  constructor(renderer) {
    this.r = renderer; this.cam = new THREE.Camera(); this.it = new Map(); this.luz = new THREE.Vector2(innerWidth * .2, 0); this.alvo = this.luz.clone(); this.geo = new THREE.PlaneGeometry(1, 1);
    addEventListener('pointermove', e => this.alvo.set(e.clientX, e.clientY), { passive: true });
  }
  textura(mip) { const s = this.r.getDrawingBufferSize(new THREE.Vector2()), n = mip ? 'a' : 'b'; let t = this[n]; if (!t || t.image.width !== s.x || t.image.height !== s.y) { t?.dispose(); t = this[n] = new THREE.FramebufferTexture(s.x, s.y); t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = mip; } return t; }
  item(el) {
    let m = this.it.get(el); if (m) return m; const t = TIPOS[el.dataset.vidro], u = { uCena: { value: null }, uR: { value: new THREE.Vector4() }, uTela: { value: new THREE.Vector2() }, uLuz: { value: this.luz }, uRaio: { value: 0 }, uBorda: { value: t.borda }, uForca: { value: t.forca }, uFosco: { value: t.fosco }, uBranco: { value: t.branco }, uOp: { value: 0 }, uLente: { value: t.lente ?? 0 }, uZoom: { value: t.zoom ?? 1 } };
    m = new THREE.Mesh(this.geo, new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERT, fragmentShader: FRAG.replaceAll('DPR', this.r.getPixelRatio().toFixed(3)), transparent: true, side: THREE.DoubleSide, depthTest: false, depthWrite: false, toneMapped: false })); m.frustumCulled = false; m.userData = { u, el, raio: parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0 }; this.it.set(el, m); return m;
  }
  desenhar(dt) {
    this.luz.lerp(this.alvo, 1 - Math.exp(-5 * dt)); const grupos = this.gr ??= [new THREE.Scene(), new THREE.Scene()], els = document.querySelectorAll('[data-vidro]');
    grupos.forEach(g => g.clear());
    for (const el of els) {
      const r = el.getBoundingClientRect(); if (r.width < 4 || r.bottom < 0 || r.top > innerHeight) continue; const op = parseFloat(getComputedStyle(el).opacity) * (el.dataset.vidro === 'lente' ? parseFloat(getComputedStyle(el.parentElement).opacity) : 1); if (op < .01) continue;
      const m = this.item(el), u = m.userData.u; u.uR.value.set(r.left + r.width / 2, r.top + r.height / 2, r.width, r.height); u.uTela.value.set(innerWidth, innerHeight); u.uRaio.value = m.userData.raio; u.uOp.value = op; m.renderOrder = grupos[0].children.length; grupos[+(el.dataset.vidro === 'lente')].add(m);
    }
    for (const [el, m] of this.it) if (!el.isConnected) { m.material.dispose(); this.it.delete(el); }
    const auto = this.r.autoClear, sh = this.r.shadowMap.needsUpdate; this.r.autoClear = false; const z = new THREE.Vector2();
    grupos.forEach((g, i) => { if (!g.children.length) return; const t = this.textura(!i); this.r.copyFramebufferToTexture(t, z); if (!i) { const gl = this.r.getContext(); this.r.state.activeTexture(gl.TEXTURE0); this.r.state.bindTexture(gl.TEXTURE_2D, this.r.properties.get(t).__webglTexture); gl.generateMipmap(gl.TEXTURE_2D); this.r.state.unbindTexture(); } g.children.forEach(m => { m.userData.u.uCena.value = t; }); this.r.render(g, this.cam); });
    this.r.autoClear = auto; this.r.shadowMap.needsUpdate = sh;
  }
}
