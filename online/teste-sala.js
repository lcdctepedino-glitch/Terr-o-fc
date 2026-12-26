// node teste-sala.js: campeonatos inteiros com 1 a 32 pessoas, sem rede
const assert = require('assert'); Object.assign(globalThis, require('../motor.js')); const L = require('./sala.js'), base = require('../elencos.json'), fora = require('../continente.json');
let maior = 0, disp = 0;
for (const comp of ['liga', 'nacional', 'continental']) for (const n of [1, 2, 3, 7, 8, 9, 13, 17, 32]) {
  let agora = 1e12, E = { ...L.novaSala(comp, 'Normal'), dono: 'p0' }; const jogs = [...Array(n).keys()].map(i => ({ id: 'p' + i, nome: 'Pessoa ' + i, dados: {} }));
  E = L.comecarEscolha(E, agora); assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null);
  const u = new Set(); jogs.forEach((j, i) => { if (i && i % 4 === 0) return; const t = novoTime(j.nome, '3-5-2', 'Posse', false); while (t.elenco.length + t.banco.length < 16) { const c = sortearElenco(base, t, u).cartas.find(c => cabe(t, c, u)); contratar(t, c); u.add(c.chave); } mudarForma(t, '4-3-3'); j.dados = { n: 1, ...L.fecharTime(t), k: [...t.elenco, ...t.banco].map(c => c.chave) }; });
  E = L.montarCampeonato(E, jogs, agora, base, fora); const S0 = L.abrirSala(E, jogs, base, fora);
  assert.equal(S0.times.length, comp === 'liga' ? Math.max(8, n + n % 2) : comp === 'nacional' ? (n > 16 ? 32 : 16) : 32); S0.times.forEach(t => assert.equal(t.elenco.length, 11));
  const ks = S0.times.flatMap(t => [...t.elenco, ...t.banco].map(c => c.chave)); assert.equal(new Set(ks).size, ks.length, 'jogador repetido');
  let r = 0; while (E.fase !== 'fim') { E = JSON.parse(JSON.stringify(E)); maior = Math.max(maior, JSON.stringify(E).length);
    if (E.fase === 'rodada') { r++; const f = L.faltam(E, jogs, []); assert(f.length); assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null); f.forEach(h => { const j = jogs.find(j => j.id === h); j.dados = { ...j.dados, pronto: `1-${E.S.rodada}a` }; }); E = L.proximoPasso(E, jogs, [], agora, base, fora); assert.equal(E.jogo.tempo, 0); }
    else if (!E.jogo.tempo) { agora = E.jogo.ini + L.TEMPO.meio + 2000; assert.equal(L.minutoDe(E.jogo, agora), 45); if (r % 2) assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null); E = L.proximoPasso(E, jogs, r % 2 ? jogs.map(j => j.id) : [], r % 2 ? agora : agora + L.TEMPO.intervalo, base, fora); assert.equal(E.jogo.tempo, 1); }
    else { agora = E.jogo.ini + L.TEMPO.meio + L.TEMPO.fim; const ps = L.passosSala(E), pens = E.jogo.pens.filter(Boolean); disp += pens.length; assert(pens.every(l => gols(l)[0] !== gols(l)[1]));
      if (ps) { assert.equal(L.proximoPasso(E, jogs, [], agora, base, fora), null, 'espera os pênaltis'); agora += ps * L.TEMPO.batida; assert.equal(L.batidaDe(E, agora), ps); } E = L.proximoPasso(E, jogs, [], agora, base, fora); } }
  const S = L.abrirSala(E, jogs, base, fora); if (comp === 'liga') { assert.equal(S.rodada, S.cal.length); S.times.forEach(t => assert.equal(t.J, S.cal.length)); } else { assert(S.campeao >= 0); S.times.forEach((t, i) => assert.equal(!!S.quedas[i], i !== S.campeao)); }
  assert.equal(S.times.reduce((a, t) => a + t.GP - t.GC, 0), 0); console.log(comp, n, 'pessoas,', r, 'rodadas com gente,', S.cal.length, 'no total');
}
assert(disp); console.log('maior estado', maior, 'bytes;', disp, 'disputas de pênaltis');
