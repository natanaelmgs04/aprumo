// regras de combinacao herdadas do Atelier Prive; sem DOM, para poder testar
export const PARTES = ['paleto', 'colete', 'camisa', 'calca', 'sapato', 'relogio', 'abotoadura'];
export const indice = cat => Object.fromEntries([...cat.ternos, ...cat.camisas, ...cat.sapatos, ...(cat.acessorios ?? [])].map(p => [p.id, p]));
export function valido(look, cat) {
  if (!look || typeof look !== 'object') return null;
  const listas = { paleto: cat.ternos, calca: cat.ternos, colete: cat.ternos.filter(t => t.colete), camisa: cat.camisas, sapato: cat.sapatos, relogio: cat.acessorios.filter(a => a.tipo === 'relogio'), abotoadura: cat.acessorios.filter(a => a.tipo === 'abotoadura') }, r = {};
  for (const k of PARTES) { const id = look[k] ?? null; if (id !== null && !listas[k].some(p => p.id === id)) return null; r[k] = id; }
  return PARTES.some(k => r[k]) ? completa(r, indice(cat)) : null;
}
/** abotoadura so existe em punho duplo */
export const completa = (l, B) => B[l.camisa]?.punho === 'duplo' ? l : { ...l, abotoadura: null };
export function analisar(l, B) {
  const J = B[l.paleto], T = B[l.calca], V = B[l.colete], S = B[l.camisa], P = B[l.sapato], n = [], mais = (t, s) => n.push([t, s]);
  let f = J ? J.formalidade : T ? T.formalidade - 1.6 : 1.5;
  if (V) f += .3; if (J && T && J !== T) f -= .5;
  if (S) { if (S.id === 'c1' || S.id === 'c2') f += .3; if (S.id === 'c7') f -= .3; if (S.estampa !== 'liso') f -= .2; } else if (J || T) f -= 1;
  f -= P ? .35 : .5; f = Math.max(1, Math.min(5, f));
  const base = J || T, claro = base?.tom === 'claro';
  if (J && !S) mais('ruim', 'Falta a camisa por baixo do paletó.');
  if (V && T !== V) mais('ruim', 'O colete preto pede a calça do mesmo terno.');
  if (V && J && J !== V) mais('ruim', 'O colete preto pede o paletó do mesmo terno.');
  if (J && T && J !== T) {
    if (J.tom !== 'claro' && T.tom !== 'claro') mais('ruim', 'Dois tons escuros de costumes diferentes parecem um terno trocado. Busque contraste.');
    else if (J.tom === 'claro' && T.tom === 'claro') mais('ruim', 'Dois tons claros de costumes diferentes ficam lavados. Junte claro com escuro.');
    else mais('bom', 'Paletó e calça de costumes diferentes, com bom contraste.');
  }
  if (base && P) {
    if (base.tom === 'preto' && P.tom === 'marrom') mais('ruim', 'Com preto, o loafer preto fica melhor que o marrom.');
    if (claro && P.tom === 'marrom') mais('bom', 'Marrom com tom claro é clássico para eventos de dia.');
    if (base.id === 's1' && P.tom === 'marrom') mais('bom', 'Azul-marinho com marrom é um clássico da alfaiataria italiana.');
    if (claro && P.tom === 'preto') mais('info', 'Sapato preto deixa o tom claro mais sóbrio. O marrom deixa mais leve.');
  }
  if (S && base) {
    if (S.id === 'c7' && base.tom === 'preto') mais('info', 'Preto sobre preto: noturno e ousado.');
    if (S.id === 'c7' && claro) mais('ruim', 'Camisa preta com tom claro cria contraste duro. Uma camisa clara harmoniza melhor.');
    if (S.id === 'c6' && ['s1', 's4'].includes(base.id)) mais('bom', 'Rosa com marinho ou cinza é elegante e atual.');
    if (S.estampa !== 'liso' && base.estampa === 'gales') mais('ruim', 'Listra com príncipe de gales é estampa sobre estampa.');
    if (['c3', 'c4'].includes(S.id) && base.id === 's1') mais('bom', 'Azul sobre azul-marinho: tom sobre tom.');
    if (S.id === 'c4' && base.id === 's2') mais('info', 'Tons de azul próximos. Uma camisa branca destaca melhor a estampa.');
  }
  if (S?.punho === 'duplo' && !l.abotoadura) mais('info', 'Punho duplo: use abotoaduras.');
  if (V && !J) mais('info', 'Colete sem paletó: moderno e menos formal.');
  if (!P && base) mais('info', 'Escolha os sapatos para fechar o look.');
  if (J && S) mais('info', 'Sem gravata, deixe o primeiro botão aberto.');
  const dia = claro; let ocasiao;
  if (!base && !S) ocasiao = 'Comece por uma peça';
  else if (f >= 4.4) ocasiao = 'Casamento à noite ou cerimônia';
  else if (f >= 3.8) ocasiao = dia ? 'Casamento de dia ou evento de trabalho' : 'Reunião importante ou evento de trabalho';
  else if (f >= 3.1) ocasiao = dia ? 'Evento de dia ou almoço de negócios' : 'Escritório ou almoço de negócios';
  else if (f >= 2.2) ocasiao = 'Jantar ou encontro com amigos';
  else ocasiao = 'Casual elegante';
  const ordem = { ruim: 0, bom: 1, info: 2 }; n.sort((a, b) => ordem[a[0]] - ordem[b[0]]);
  return { f, ocasiao, notas: n };
}
const OCASIOES = [
  [/velori|enterro|funeral|luto/, { alvo: 4.7, tom: 'preto', nome: 'uma despedida', liso: 1 }],
  [/gala|black ?tie|formatura|premiac|opera/, { alvo: 4.9, noite: 1, nome: 'uma noite de gala', liso: 1 }],
  [/casamento|noivado|padrinho|bodas/, { alvo: 4.6, noite: 1, nome: 'um casamento', liso: 1, varia: { alvo: 3.6, dia: 1, nome: 'um casamento de dia' } }],
  [/batizado|missa|culto|igreja|comunhao|crisma/, { alvo: 3.9, nome: 'uma cerimônia na igreja', liso: 1 }],
  [/entrevista|reuniao|apresentac|cliente|audiencia|banca|palestra/, { alvo: 4.2, escuro: 1, nome: 'um compromisso de trabalho', liso: 1 }],
  [/almoco|brunch|cafe/, { alvo: 3.3, dia: 1, nome: 'um almoço' }],
  [/escritorio|trabalho|expediente|empresa|negocio/, { alvo: 3.7, nome: 'o escritório' }],
  [/jantar|encontro|date|namorad|aniversario|festa|bar|happy|balada|show|teatro/, { alvo: 3.0, noite: 1, nome: 'uma saída à noite' }]];
const limpa = t => String(t ?? '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
export function lerOcasiao(texto) {
  const t = limpa(texto), dia = /\b(dia|manha|tarde|praia|campo|jardim|sol)\b/.test(t), noite = /\bnoite\b/.test(t); let o = OCASIOES.find(([r]) => r.test(t))?.[1];
  if (!o) return { alvo: 3.8, nome: null, dia, noite };
  if (dia && o.varia) o = { ...o, noite: 0, ...o.varia }; else if (dia) o = { ...o, dia: 1, noite: 0 }; if (noite) o = { ...o, noite: 1, dia: 0 };
  return o;
}
export function sugerir(texto, cat, atual = {}, sorte = Math.random) {
  const B = indice(cat), o = lerOcasiao(texto); let melhor = null, nota = -1e9;
  for (const j of cat.ternos) for (const t of cat.ternos) for (const s of cat.camisas) for (const p of cat.sapatos) for (const v of j.colete && j === t ? [null, j.id] : [null]) {
    const l = { paleto: j.id, colete: v, camisa: s.id, calca: t.id, sapato: p.id, relogio: 'r1', abotoadura: s.punho === 'duplo' ? 'a1' : null }, a = analisar(l, B), c = x => a.notas.filter(n => n[0] === x).length;
    let q = -Math.abs(a.f - o.alvo) * 4 + Math.min(c('bom'), 2) * 1.2 - c('ruim') * 6 + sorte() * 1.6;
    if (o.dia) q += j.tom === 'claro' ? 2 : j.tom === 'preto' ? -3 : 0; if (o.noite) q += j.tom === 'claro' ? -2.5 : 1; if (o.escuro && j.tom === 'claro') q -= 2;
    if (o.tom) q += j.tom === o.tom && t.tom === o.tom ? 4 : -4; if (o.tom && s.estampa === 'liso' && ['c1', 'c2'].includes(s.id)) q += 2; if (o.liso && (s.estampa !== 'liso' || j !== t)) q -= 1.5;
    if (atual.paleto === j.id && atual.camisa === s.id) q -= 5;
    if (q > nota) { nota = q; melhor = { look: l, a }; }
  }
  const { look, a } = melhor, J = B[look.paleto], T = B[look.calca], S = B[look.camisa], pq = a.notas.find(n => n[0] === 'bom')?.[1] ?? (J.tom === 'claro' ? 'O tom claro combina com a luz do dia.' : 'O tom escuro e liso mantém o conjunto sóbrio.');
  const abre = o.nome ? `Para ${o.nome}: ` : limpa(texto).trim() ? 'Não reconheci essa ocasião, então escolhi um look versátil: ' : 'Um look versátil: ';
  return { look, motivo: `${abre}${J === T ? `${J.tipo.toLowerCase()} ${J.nome.toLowerCase()}` : `paletó ${J.nome.toLowerCase()} e calça ${T.nome.toLowerCase()}`}, camisa ${S.nome.toLowerCase()} e ${B[look.sapato].nome.toLowerCase()}. ${pq}`, reconheceu: !!o.nome };
}
