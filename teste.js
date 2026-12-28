// node teste.js: simula temporadas e confere regras e equilíbrio
const assert = require('assert'), M = require('./motor.js'), base = require('./elencos.json');
const cal = M.calendario(8), pares = new Set(cal.flat().map(String));
assert.equal(cal.length, 14); assert.equal(pares.size, 56); cal.forEach(r => assert.equal(new Set(r.flat()).size, 8));
// Melhor uso do banco: a formação e os onze de maior nota, cada um na sua posição
function melhores(t) {
  const todos = [...t.elenco, ...t.banco].sort((a, b) => b.nota - a.nota); let m = null;
  for (const f in M.FORM) { const n = { ...M.FORM[f].n }, e = todos.filter(c => n[c.pos]-- > 0); if (e.length < 11) continue;
    const x = { ...t, forma: f, elenco: e, banco: todos.filter(c => !e.includes(c)) }, g = M.forca(x), s = g.atq + g.def; if (!m || s > m[0]) m = [s, x]; }
  Object.assign(t, { forma: m[1].forma, elenco: m[1].elenco, banco: m[1].banco });
}
for (let vez = 0; vez < 200; vez++) { // mudar de formação mantém os onze, desconta a nota e volta ao normal
  const t = M.novoTime('x', '4-2-4', 'Posse', false), u = new Set(); while (t.elenco.length + t.banco.length < 16) { const c = M.sortearElenco(base, t, u).cartas.find(c => M.cabe(t, c, u)); M.contratar(t, c); u.add(c.chave); }
  const foto = () => JSON.stringify(t.elenco.map(c => [c.chave, c.pos, c.nota]).sort()), onze = () => t.elenco.map(c => c.chave).sort().join(), antes = foto(), ids = onze(), bc = JSON.stringify(t.banco), nota = Object.fromEntries(t.elenco.map(c => [c.chave, c.nota]));
  M.mudarForma(t, '4-3-3'); let fora = t.elenco.filter(c => c.nat); assert.equal(fora.length, 1); assert.equal(fora[0].nat + fora[0].pos, 'ATAMEI'); assert.equal(fora[0].nota, Math.round(nota[fora[0].chave] * .95));
  const outro = t.elenco.find(c => c.pos === 'ATA'); M.trocarPosicao(t, fora[0].chave, outro.chave); fora = t.elenco.filter(c => c.nat); assert.equal(fora.length, 1); assert.equal(fora[0], outro); assert.equal(outro.nota, Math.round(nota[outro.chave] * .95));
  for (const f of [...Object.keys(M.FORM), ...Object.keys(M.FORM).reverse()]) { M.mudarForma(t, f); assert.equal(onze(), ids); assert.equal(JSON.stringify(t.banco), bc);
    for (const p in M.FORM[f].n) assert.equal(t.elenco.filter(c => c.pos === p).length, M.FORM[f].n[p]); t.elenco.forEach(c => assert.equal(c.nota, Math.round(nota[c.chave] * (1 - M.perda(c, c.pos) / 100)))); assert(t.elenco.every(c => c.pos !== 'GOL' || !c.nat)); assert(!t.elenco.some(c => M.perda(c, c.pos) === 40), 'atacante na zaga'); }
  M.mudarForma(t, '4-2-4'); assert.equal(foto(), antes);
  const b = t.banco.find(c => c.pos !== 'GOL'), n = b?.nota, s = t.elenco.find(c => c.pos === 'ZAG'); if (b) { M.substituir(t, s.chave, b.chave); assert.equal(b.pos, 'ZAG'); assert.equal(b.nota, Math.round(n * (1 - M.perda(b, 'ZAG') / 100))); assert(t.banco.includes(s)); M.substituir(t, b.chave, s.chave); assert.equal(foto(), antes); assert.equal(b.nota, n); }
}
let N = 1500, gols = 0, jogos = 0, emp = 0, casaV = 0, tit = 0, campeaoP = 0, z = 0; const porForma = {};
for (let s = 0; s < N; s++) {
  const usados = new Set(), ts = [0,1,2,3,4,5,6,7].map(i => M.novoTime('T' + i, M.sorteia(Object.keys(M.FORM)), M.sorteia(M.ESTILOS), i > 0));
  for (let k = 0; k < 16; k++) ts.forEach((t, i) => {
    if (i) return M.escolhaCpu(base, t, usados);
    const c = M.sortearElenco(base, t, usados).cartas.find(c => M.cabe(t, c, usados)); M.contratar(t, c); usados.add(c.chave);
  });
  melhores(ts[0]); assert.equal(ts[0].banco.length, 5);
  ts.forEach(t => { assert.equal(t.elenco.length, 11); for (const p in M.FORM[t.forma].n) assert.equal(M.vagas(t, p), 0); });
  assert.equal(new Set(ts.flatMap(t => t.elenco.map(c => c.chave))).size, 88);
  cal.flat().forEach(([a, b]) => {
    ts.forEach((t, i) => { if (i) t.estilo = M.sorteia(M.ESTILOS); });
    const [x, y] = M.jogoCpu(ts[a], ts[b]); gols += x + y; jogos++; emp += x === y; casaV += x > y; });
  const tb = M.tabela(ts); tit += tb[0] === ts[0]; campeaoP += tb[0].P; z += ts[0].P;
  ts.forEach(t => (porForma[t.forma] ??= []).push(t.P));
}
const pc = x => (100 * x).toFixed(1) + '%';
console.log('gols/jogo', (gols/jogos).toFixed(2), 'empates', pc(emp/jogos), 'mandante', pc(casaV/jogos), '| título pegando sempre o melhor', pc(tit/N), 'pontos do campeão', (campeaoP/N).toFixed(1));
{ const t = M.novoTime('x', '3-5-2', 'Posse', false), u = new Set(); while (M.vagas(t, 'MEI') + M.vagas(t, 'ZAG') + M.vagas(t, 'ATA') + M.vagas(t, 'GOL')) { const c = M.sortearElenco(base, t, u).cartas.find(c => c.pos !== 'LAT' && M.cabe(t, c, u) && M.vagas(t, c.pos) > 0); if (c) { M.contratar(t, c); u.add(c.chave); } } assert.equal(M.vagas(t, 'LAT'), 0); assert(!t.elenco.some(c => c.pos === 'LAT')); const g = M.forca(t); assert(g.atq > 0 && g.def > 0); }
for (const f in porForma) console.log(f, 'pontos médios', (porForma[f].reduce((a,b)=>a+b)/porForma[f].length).toFixed(2));
// efeito do estilo, com o mesmo elenco dos dois lados
const u = new Set(), a = M.novoTime('a','4-4-2','Pressão', true); while (a.elenco.length < 11) M.escolhaCpu(base, a, u);
for (const e of M.ESTILOS) { const b = { ...a, estilo: e }; let v = 0, d = 0; for (let i = 0; i < 20000; i++) { const ev = [...M.meioTempo(a,b,0), ...M.meioTempo(a,b,1)], s = M.conta(ev,true) - M.conta(ev,false); v += s>0; d += s<0; } console.log('Pressão em casa x', e, 'vitória', pc(v/2e4), 'derrota', pc(d/2e4)); }

// Copas
const fora = require('./continente.json'), sel = require('./selecoes.json');
// campeões: todos existem na base, e o sorteio só sai deles enquanto houver quem sirva
{ const todos = { ...base, ...sel }; for (const k of M.CAMPEOES) assert(todos[k], k); assert(M.CAMPEOES.has('Flamengo|1981') && M.CAMPEOES.has('Atlético-MG|1971') && !M.CAMPEOES.has('América-MG|1971') && !M.CAMPEOES.has('Flamengo|1971'));
  for (const b of [base, sel]) { const t = M.novoTime('x', '4-3-3', 'Posse', false), u = new Set(), v = new Set(); for (let i = 0; i < 3000; i++) { const k = M.sortearElenco(b, t, u, M.QUEM[1]).chave; assert(M.CAMPEOES.has(k)); v.add(k); } assert.equal(v.size, Object.keys(b).filter(k => M.CAMPEOES.has(k)).length); console.log('campeões no sorteio', v.size);
    const tudo = new Set(Object.keys(b).filter(k => M.CAMPEOES.has(k)).flatMap(k => b[k].map(l => l[0] + '|' + k))); assert(!M.CAMPEOES.has(M.sortearElenco(b, t, tudo, M.QUEM[1]).chave)); } }
for (const quem of M.QUEM) for (const comp of ['nacional', 'continental', 'selecoes']) {
  const pool = comp === 'selecoes' ? sel : base;
  const n = 600, cont = {}; let tit = 0, final = 0, med = 0, cg = 0, meu = 0;
  for (let s = 0; s < n; s++) {
    const t = M.novoTime('Eu', M.sorteia(Object.keys(M.FORM)), 'Posse', false), u = new Set(), S = { comp, quem, times: [t], rodada: 0 };
    while (t.elenco.length + t.banco.length < 16) { const c = M.sortearElenco(pool, t, u, quem).cartas.find(c => M.cabe(t, c, u)); M.contratar(t, c); u.add(c.chave); } melhores(t);
    M.iniciarCopa(S, pool, fora);
    assert.equal(S.times.length, M.COMPS[comp].times); assert.equal(new Set(S.times.map(x => x.nome)).size, S.times.length);
    S.times.slice(1).forEach(x => { assert.equal(x.elenco.length, 11); assert(!x.elenco.some(c => u.has(c.chave))); med += M.geral(x) / (S.times.length - 1); }); meu += M.geral(t);
    let fim = false; while (!fim) { const r = S.cal[S.rodada]; assert.equal(new Set(r.flat()).size, r.length * 2); fim = M.avancar(S, r.map(([a, b]) => M.jogoCpu(S.times[a], S.times[b], M.neutro(S)))); }
    assert.equal(S.rodada, { nacional: 7, continental: 13, selecoes: 7 }[comp]); assert.equal(S.campeao === 0, !S.caiu);
    tit += S.campeao === 0; const k = S.caiu || 'campeão'; cont[k] = (cont[k] || 0) + 1;
  }
  console.log(quem, comp, 'título', pc(tit / n), 'média minha', (meu/n).toFixed(1), 'deles', (med/n).toFixed(1), cont);
}
