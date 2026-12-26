// monta em dist/ a versao sem servidor (GitHub Pages): copia public/ e so os arquivos do three que o app usa
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), D = path.join(R, 'dist'), T = path.join(R, 'node_modules/three'), vistos = new Set();
fs.rmSync(D, { recursive: true, force: true }); fs.cpSync(path.join(R, 'public'), D, { recursive: true, filter: f => !f.endsWith('miniaturas.html') });
const acha = (nome, de) => nome === 'three' ? path.join(T, 'build/three.module.js') : nome.startsWith('three/addons/') ? path.join(T, 'examples/jsm', nome.slice(13)) : nome.startsWith('.') ? path.resolve(path.dirname(de), nome) : null;
function segue(f) {
  if (vistos.has(f)) return; vistos.add(f); if (f.startsWith(T)) { const s = path.join(D, 'three', path.relative(T, f)); fs.mkdirSync(path.dirname(s), { recursive: true }); fs.copyFileSync(f, s); }
  for (const m of fs.readFileSync(f, 'utf8').matchAll(/(?:from|import)\s*\(?\s*['"]([^'"\n]+)['"]/g)) { const n = acha(m[1], f); if (n && fs.existsSync(n)) segue(n); }
}
segue(path.join(R, 'public/js/app.js')); fs.copyFileSync(path.join(T, 'LICENSE'), path.join(D, 'three/LICENSE'));
const h = path.join(D, 'index.html'); fs.writeFileSync(h, fs.readFileSync(h, 'utf8').replace('<html lang="pt-BR">', '<html lang="pt-BR" data-local>')); fs.writeFileSync(path.join(D, '.nojekyll'), '');
console.log('dist/ pronta:', [...vistos].filter(f => f.startsWith(T)).length, 'arquivos do three');
