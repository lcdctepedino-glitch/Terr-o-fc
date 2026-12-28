// node teste-sala.js: campeonatos inteiros com 1 a 32 pessoas, sem rede
const assert = require('assert'); Object.assign(globalThis, require('../motor.js')); const L = require('./sala.js'), clubes = require('../elencos.json'), sel = require('../selecoes.json'), fora = require('../continente.json');
const QUAIS = process.argv[2] ? [process.argv[2]] : Object.keys(COMPS); // node teste-sala.js liga: só uma, para rodar em paralelo
let maior = 0, disp = 0, paradas = 0;
for (const comp of QUAIS) for (const quem of QUEM) for (const n of [1, 2, 3, 7, 8, 9, 13, 17, 32]) {
  const base = comp === 'selecoes' ? sel : clubes;
  let agora = 1e12, E = { ...L.novaSala(comp, 'Normal'), dono: 'p0' }; E.cfg.quem = quem; const jogs = [...Array(n).keys()].map(i => ({ id: 'p' + i, nome: 'Pessoa ' + i, dados: {} }));
  E = L.comecarEscolha(E, agora); assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null);
  const u = new Set(); jogs.forEach((j, i) => { if (i && i % 4 === 0) return; const t = novoTime(j.nome, '3-5-2', 'Posse', false); while (t.elenco.length + t.banco.length < 16) { const c = sortearElenco(base, t, u, quem).cartas.find(c => cabe(t, c, u)); contratar(t, c); u.add(c.chave); } mudarForma(t, '4-3-3'); j.dados = { n: 1, ...L.fecharTime(t), k: [...t.elenco, ...t.banco].map(c => c.chave) }; });
  E = L.montarCampeonato(E, jogs, agora, base, fora); const S0 = L.abrirSala(E, jogs, base, fora);
  assert.equal(S0.times.length, comp === 'liga' ? Math.max(8, n + n % 2) : comp === 'nacional' ? (n > 16 ? 32 : 16) : 32); S0.times.forEach(t => assert.equal(t.elenco.length, 11));
  const ks = S0.times.flatMap(t => [...t.elenco, ...t.banco].map(c => c.chave)); assert.equal(new Set(ks).size, ks.length, 'jogador repetido');
  let r = 0; while (E.fase !== 'fim') { E = JSON.parse(JSON.stringify(E)); maior = Math.max(maior, JSON.stringify(E).length);
    if (E.fase === 'rodada') { r++; const f = L.faltam(E, jogs, []); assert(f.length); assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null); f.forEach(h => { const j = jogs.find(j => j.id === h); j.dados = { ...j.dados, pronto: `1-${E.S.rodada}a` }; }); E = L.proximoPasso(E, jogs, [], agora, base, fora); assert.equal(E.jogo.tempo, 0); }
    else if (!E.jogo.tempo) {
      // a primeira pessoa em campo para o jogo, muda a formação e volta; na quarta vez não pode
      const h = L.faltam(E, jogs, [])[0], j = jogs.find(x => x.id === h), k = E.S.times.findIndex(t => t.h === h), q = E.S.cal[E.S.rodada].findIndex(p => p.includes(k)); let t = E.jogo.ini + 3000;
      if (L.completo(j.dados, 1)) for (let v = 0; v < 4; v++) { const P = L.pararJogo(E, h, 0, t); if (v === 3) { assert.equal(P, null, 'só três paradas'); break; }
        const d = P.jogo.pausa.desde, m = L.minutoDe(P.jogo, d); assert(m > 0 && m < 45); assert.equal(L.minutoDe(P.jogo, d + 9000), m, 'congela'); assert.equal(L.proximoPasso(P, jogs, jogs.map(j => j.id), d + 9000, base, fora), null);
        const tm = L.abrirTime(j.dados, j.nome, false, base, fora); mudarForma(tm, v % 2 ? '4-3-3' : '5-4-1'); j.dados = { ...j.dados, ...L.fecharTime(tm) };
        const V = L.voltarJogo(P, jogs, h, 0, true, d + 9000, base, fora); assert.equal(V.jogo.paradas[k], v + 1); assert.equal(L.minutoDe(V.jogo, d + 9100), m); assert.equal(L.minutoDe(V.jogo, d + 10600), L.minutoDe(E.jogo, d + 100), 'segue de onde parou');
        assert.deepEqual(V.jogo.ev[q].filter(e => e.min <= m), P.jogo.ev[q].filter(e => e.min <= m), 'o que já aconteceu fica'); V.jogo.ev.forEach((l, x) => x === q || assert.deepEqual(l, P.jogo.ev[x])); E = V; t = d + 11500; paradas++; }
      agora = L.apitoDe(E.jogo) + 2000; assert.equal(L.minutoDe(E.jogo, agora), 45); if (r % 2) assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null); E = L.proximoPasso(E, jogs, r % 2 ? jogs.map(j => j.id) : [], r % 2 ? agora : agora + L.TEMPO.intervalo, base, fora); assert.equal(E.jogo.tempo, 1); }
    else { agora = E.jogo.ini + L.TEMPO.meio + L.TEMPO.fim; const ps = L.passosSala(E), pens = E.jogo.pens.filter(Boolean); disp += pens.length; assert(pens.every(l => gols(l)[0] !== gols(l)[1]));
      if (ps) { assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null, 'espera os pênaltis'); agora += ps * L.TEMPO.batida; assert.equal(L.batidaDe(E, agora), ps); } E = L.proximoPasso(E, jogs, [], agora, base, fora); } }
  const S = L.abrirSala(E, jogs, base, fora); jogs.forEach((_, i) => assert.equal(S.res.flatMap(x => x[1]).filter(x => x[0] === i || x[1] === i).length, S.times[i].J, 'todos os jogos anotados')); if (comp === 'liga') { assert.equal(S.rodada, S.cal.length); S.times.forEach(t => assert.equal(t.J, S.cal.length)); } else { assert(S.campeao >= 0); S.times.forEach((t, i) => assert.equal(!!S.quedas[i], i !== S.campeao)); }
  assert.equal(S.times.reduce((a, t) => a + t.GP - t.GC, 0), 0); console.log(comp, n, 'pessoas,', r, 'rodadas com gente,', S.cal.length, 'no total');
}
// Liga só entre amigos: ninguém do computador, cada um pega todos os outros o mesmo número de vezes, e no ímpar um folga
if (QUAIS.includes('liga')) for (const n of [2, 3, 4, 5, 7, 10, 11, 32]) {
  const jogs = [...Array(n).keys()].map(i => ({ id: 'p' + i, nome: 'P' + i, dados: {} })); let agora = 1e12, E = { ...L.novaSala('liga', 'Normal'), dono: 'p0' }; E.cfg.adv = L.ADV[1];
  E = L.montarCampeonato(L.comecarEscolha(E, agora), jogs, agora, clubes, fora); assert.equal(E.S.times.length, n); assert(E.S.times.every(t => t.h));
  const turnos = n + n % 2 > 10 ? 1 : 2, vs = {}; E.S.cal.forEach(r => { assert.equal(r.length, Math.floor(n / 2)); assert.equal(new Set(r.flat()).size, r.length * 2); r.forEach(p => { const k = [...p].sort((a, b) => a - b).join(); vs[k] = (vs[k] || 0) + 1; }); });
  assert.equal(Object.keys(vs).length, n * (n - 1) / 2); assert(Object.values(vs).every(v => v === turnos));
  for (let i = 0; E.fase !== 'fim'; i++) { assert(i < 300); agora += 200000; E = L.proximoPasso(E, jogs, [], agora, clubes, fora) || E; } E.S.times.forEach(t => assert.equal(t.J, (n - 1) * turnos)); console.log('só amigos', n);
}
// Copas só entre amigos: chave do tamanho da turma, sem computador; fora dos números que fecham, completa
for (const comp of QUAIS) if (L.CABEM[comp]) for (const n of [...L.CABEM[comp], 3, 6]) for (const jeito of ['escolha', 'draft']) { if (n > 8 && jeito === 'draft') continue;
  const base = comp === 'selecoes' ? sel : clubes, jogs = [...Array(n).keys()].map(i => ({ id: 'p' + i, nome: 'P' + i, dados: {} })); let agora = 1e12, E = { ...L.novaSala(comp, 'Normal'), dono: 'p0' }; E.cfg.adv = L.ADV[1];
  if (jeito === 'draft') { E = L.comecarDraft(E, jogs, agora); while (E.fase === 'draft') E = L.proximoPasso(E, jogs, [], agora = E.prazo, base, fora); } else E = L.montarCampeonato(L.comecarEscolha(E, agora), jogs, agora, base, fora);
  if (!L.CABEM[comp].includes(n)) { assert.equal(E.S.times.length, comp === 'nacional' ? 16 : 32); continue; }
  assert.equal(E.S.times.length, n); assert(E.S.times.every(t => t.h)); if (comp !== 'nacional') assert.equal(E.S.grupos.length, n / 4); const fases = [];
  for (let i = 0; E.fase !== 'fim'; i++) { assert(i < 300); const m = E.S.mata; if (m && fases.at(-1)?.nome !== m.nome) fases.push(m); agora += 200000; E = L.proximoPasso(E, jogs, [], agora, base, fora) || E; }
  assert.equal(fases.length, Math.log2(comp === 'nacional' ? n : n / 2)); fases.forEach((m, i) => { assert.equal(new Set(m.pares.flat()).size, 2 ** (fases.length - i)); });
  if (comp !== 'nacional' && n > 4) fases[0].pares.forEach(([a, b]) => assert(!E.S.grupos.some(g => g.includes(a) && g.includes(b)), 'mesmo grupo na primeira fase'));
  assert(E.S.campeao >= 0); assert.equal(Object.keys(E.S.quedas).length, n - 1); console.log('só amigos', comp, n, jeito, fases.map(f => f.nome).join(' > '));
}
// Pausa: nada anda, nem com o prazo vencido; ao continuar, o tempo recomeça e os prontos confirmam de novo
{ const jogs = ['p0', 'p1'].map(id => ({ id, nome: id, dados: {} })); let E = { ...L.novaSala('liga', 'Normal'), dono: 'p0' }, t = 1e12;
  assert.equal(L.pausarSala(L.comecarEscolha(E, t), 'p0'), null); let D = L.pausarSala(L.comecarDraft(E, jogs, t), 'p1'); assert.equal(L.pausarSala(D, 'p0'), null); assert.equal(L.proximoPasso(D, jogs, ['p0', 'p1'], t + 1e9, clubes, fora), null);
  assert.equal(L.escolherDraft(D, jogs, L.vezDe(D), '83257|Flamengo|2019', t, clubes, fora), null); D = L.continuarSala(D, t + 1e9); assert.equal(D.prazo, t + 1e9 + L.TEMPO.vez); assert(L.escolherDraft(D, jogs, L.vezDe(D), '83257|Flamengo|2019', t + 1e9, clubes, fora)); assert.equal(L.continuarSala(D, t), null);
  E = L.montarCampeonato(L.comecarEscolha(E, t), jogs, t, clubes, fora); jogs[0].dados.pronto = L.marcaDe(E); assert.deepEqual(L.faltam(E, jogs, []), ['p1']); E = L.pausarSala(E, 'p0'); assert.equal(L.proximoPasso(E, jogs, ['p0', 'p1'], t + 1e10, clubes, fora), null);
  E = L.continuarSala(E, t + 1e10); assert.equal(L.faltam(E, jogs, []).length, 2); assert.equal(L.proximoPasso(E, jogs, [], t + 1e10 + 1000, clubes, fora), null); jogs.forEach(j => j.dados.pronto = L.marcaDe(E)); E = L.proximoPasso(E, jogs, [], t + 1e10 + 1000, clubes, fora); assert.equal(E.fase, 'jogo'); assert.equal(L.pausarSala(E, 'p0'), null); console.log('pausa ok'); }
// Draft: ordem vai e volta, ninguém leva a mesma pessoa em ano nenhum, e o computador também não
const anos = {}; for (const [k, l] of Object.entries(clubes)) for (const x of l) (anos[x[0]] ??= []).push(x[0] + '|' + k);
for (const comp of QUAIS) for (const quem of QUEM) for (const n of [1, 2, 5, 12, ...(quem === QUEM[0] ? [32] : [])]) {
  const base = comp === 'selecoes' ? sel : clubes, jogs = [...Array(n).keys()].map(i => ({ id: 'p' + i, nome: 'P' + i, dados: i % 2 ? { n: 1, forma: '3-5-2', e: [], b: [], k: [] } : {} }));
  let agora = 1e12, E = { ...L.novaSala(comp, 'Normal'), dono: 'p0' }; E.cfg.quem = quem; E = L.comecarDraft(E, jogs, agora); const ordem = E.ordem; assert.equal(new Set(ordem).size, n); let picks, seguidas = [];
  while (E.fase === 'draft') { E = JSON.parse(JSON.stringify(E)); const id = L.vezDe(E), k = E.picks.length; seguidas.push(id); agora = E.desde; picks = E.picks;
    assert.equal(L.proximoPasso(E, jogs, [], agora + 6000, base, fora), null); const ausente = L.proximoPasso(E, jogs, [id], agora + 6000, base, fora); assert(ausente);
    if (k) { const p = E.picks[k - 1].split('|')[0]; for (const c of anos[p]?.slice(0, 3) || []) assert.equal(L.escolherDraft(E, jogs, id, c, agora, clubes, fora), null, 'pessoa já levada'); }
    if (n > 1) assert.equal(L.escolherDraft(E, jogs, ordem.find(x => x !== id), 'x|x|1', agora, base, fora), null, 'fora da vez');
    E = k % 3 ? ausente : L.proximoPasso(E, jogs, [], agora + L.TEMPO.vez, base, fora); if (E.fase === 'draft') assert.equal(E.picks.length, k + 1); }
  for (let v = 0; v < 16; v++) assert.deepEqual(seguidas.slice(v * n, v * n + n), v % 2 ? [...ordem].reverse() : ordem);
  const T = L.abrirSala(E, jogs, base, fora).times, gente = T.filter(t => t.h).flatMap(t => [...t.elenco, ...t.banco]), ids = new Set(gente.map(c => c.id)); assert.equal(ids.size, n * 16, 'pessoa repetida');
  T.forEach(t => { assert.equal(t.elenco.length, 11); if (t.h) { assert.equal(t.banco.length, 5); assert.equal(t.forma, +t.h.slice(1) % 2 ? '3-5-2' : '4-3-3'); } else t.elenco.forEach(c => assert(!ids.has(c.id), 'computador levou alguém do draft')); });
  if (quem === QUEM[1]) assert(gente.every(c => CAMPEOES.has(c.clube + '|' + c.ano))); console.log('draft', comp, quem, n);
}
assert.equal(new Set(anos[83257].map(k => k.split('|')[1])).has('Santos'), true); for (const [a, b] of [['Bruno Henrique|Flamengo|2019', 'Bruno Henrique|Flamengo|2025'], ['Gabigol|Santos|2013', 'Gabriel|Flamengo|2019']]) { const id = x => { const [nome, c, y] = x.split('|'); return clubes[c + '|' + y].find(l => l[1] === nome)[0]; }; assert.equal(id(a), id(b), a); }
assert(disp || QUAIS[0] === QUAIS.at(-1)); console.log('maior estado', maior, 'bytes;', disp, 'disputas de pênaltis,', paradas, 'paradas');
