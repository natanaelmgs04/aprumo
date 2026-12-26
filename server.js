import express from 'express'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { DatabaseSync } from 'node:sqlite';
import { valido } from './public/js/regras.js'; import { pedirIA } from './sugestao.js';
const aqui = path.dirname(fileURLToPath(import.meta.url)), cat = JSON.parse(fs.readFileSync(path.join(aqui, 'public/catalogo.json'), 'utf8'));
export function criarApp(arquivo, ia = pedirIA) {
  const db = new DatabaseSync(arquivo); db.exec('CREATE TABLE IF NOT EXISTS looks(id INTEGER PRIMARY KEY, nome TEXT NOT NULL, ocasiao TEXT NOT NULL, pecas TEXT NOT NULL, foto TEXT NOT NULL, criado TEXT NOT NULL)');
  const app = express(), sai = l => ({ ...l, pecas: JSON.parse(l.pecas) });
  app.use('/three', express.static(path.join(aqui, 'node_modules/three'), { maxAge: '1d' })); app.use(express.static(path.join(aqui, 'public')));
  app.get('/api/looks', (q, r) => r.json(db.prepare('SELECT * FROM looks ORDER BY id DESC').all().map(sai)));
  app.post('/api/looks', express.json({ limit: '600kb' }), (q, r) => {
    const { nome, ocasiao = '', pecas, foto = '' } = q.body ?? {}, n = typeof nome === 'string' ? nome.trim().slice(0, 60) : '', look = valido(pecas, cat);
    if (!n) return r.status(400).json({ erro: 'Dê um nome ao look.' });
    if (!look) return r.status(400).json({ erro: 'Este look não tem peças do seu armário.' });
    if (typeof foto !== 'string' || (foto && !/^data:image\/(jpeg|webp|png);base64,[A-Za-z0-9+/=]+$/.test(foto))) return r.status(400).json({ erro: 'A imagem do look não é válida.' });
    const { lastInsertRowid } = db.prepare('INSERT INTO looks(nome,ocasiao,pecas,foto,criado) VALUES(?,?,?,?,?)').run(n, String(ocasiao).trim().slice(0, 80), JSON.stringify(look), foto, new Date().toISOString());
    r.status(201).json(sai(db.prepare('SELECT * FROM looks WHERE id=?').get(lastInsertRowid)));
  });
  app.delete('/api/looks/:id', (q, r) => db.prepare('DELETE FROM looks WHERE id=?').run(Number(q.params.id) || 0).changes ? r.status(204).end() : r.status(404).json({ erro: 'Este look já não existe.' }));
  // com GEMINI_API_KEY no .env, a IA escolhe; sem chave ou com falha, 204 e o app usa as proprias regras
  app.post('/api/sugerir', express.json({ limit: '4kb' }), async (q, r) => { const s = await ia(q.body?.texto, cat, { atual: valido(q.body?.atual, cat) }); s ? r.json(s) : r.status(204).end(); });
  // so para gerar as miniaturas das pecas: GERAR=1 npm start
  if (process.env.GERAR) app.put('/api/miniatura/:n', express.raw({ type: 'image/webp', limit: '2mb' }), (q, r) => { if (!/^[a-z]+-[a-z0-9]+$/.test(q.params.n)) return r.status(400).end(); fs.writeFileSync(path.join(aqui, 'public/miniaturas', q.params.n + '.webp'), q.body); r.status(204).end(); });
  app.use((e, q, r, n) => r.status(e.status || 500).json({ erro: e.status === 413 ? 'A imagem ficou grande demais.' : 'Não deu para concluir. Tente de novo.' }));
  app.locals.db = db; return app;
}
if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  fs.mkdirSync(path.join(aqui, 'dados'), { recursive: true }); const porta = process.env.PORT || 4173, rede = process.argv.includes('--rede');
  criarApp(path.join(aqui, 'dados/aprumo.db')).listen(porta, rede ? '0.0.0.0' : '127.0.0.1', () => console.log(`Aprumo em http://localhost:${porta}${rede ? ' e aberto para a sua rede Wi-Fi' : ''}`));
}
