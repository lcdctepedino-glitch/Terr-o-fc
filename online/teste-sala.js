// node teste-sala.js: campeonatos inteiros com 1 a 32 pessoas, sem rede
const assert = require('assert'); Object.assign(globalThis, require('../motor.js')); const L = require('./sala.js'), clubes = require('../elencos.json'), sel = require('../selecoes.json'), fora = require('../continente.json');
let maior = 0, disp = 0, paradas = 0;
for (const comp of ['liga', 'nacional', 'continental', 'selecoes']) for (const quem of QUEM) for (const n of [1, 2, 3, 7, 8, 9, 13, 17, 32]) {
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
assert(disp); console.log('maior estado', maior, 'bytes;', disp, 'disputas de pênaltis,', paradas, 'paradas');
