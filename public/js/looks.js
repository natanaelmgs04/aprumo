// onde ficam os looks: no servidor do Aprumo ou, na versao publicada sem servidor, no proprio navegador de quem visita
import { valido } from './regras.js';
const CHAVE = 'aprumo.looks', ERRO = 'Não deu para concluir. Tente de novo.';
const servidor = async (u, o) => { let r; try { r = await fetch(u, o); } catch { throw new Error('O Aprumo está fechado no computador. Abra de novo e repita.'); } if (r.status === 204) return null; const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.erro ?? ERRO); return j; };
const json = b => ({ method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) });
export const noServidor = { local: false, lista: () => servidor('/api/looks'), salva: l => servidor('/api/looks', json(l)), apaga: id => servidor('/api/looks/' + id, { method: 'DELETE' }), pede: (texto, atual) => servidor('/api/sugerir', { ...json({ texto, atual }), signal: AbortSignal.timeout(14000) }) };
export function noNavegador(cat, guarda = localStorage) {
  const le = () => { try { const l = JSON.parse(guarda.getItem(CHAVE)); return Array.isArray(l) ? l : []; } catch { return []; } };
  const grava = l => { try { guarda.setItem(CHAVE, JSON.stringify(l)); } catch { throw new Error('O navegador não deixou guardar mais looks. Apague algum e tente de novo.'); } };
  return {
    local: true, lista: async () => le(), apaga: async id => grava(le().filter(l => l.id !== id)), pede: async () => null,
    async salva({ nome, ocasiao = '', pecas, foto = '' }) {
      const n = String(nome ?? '').trim().slice(0, 60), p = valido(pecas, cat), todos = le(); if (!n) throw new Error('Dê um nome ao look.'); if (!p) throw new Error('Este look não tem peças do seu armário.');
      const l = { id: Math.max(0, ...todos.map(x => x.id)) + 1, nome: n, ocasiao: String(ocasiao).trim().slice(0, 80), pecas: p, foto, criado: new Date().toISOString() }; grava([l, ...todos]); return l;
    },
  };
}
