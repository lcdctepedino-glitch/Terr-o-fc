// Regras do jogo, sem tela. Usado pela página e pelo teste.
// meio: linhas de meias, de trás para a frente. Com três zagueiros (3-x-x) não há laterais.
const FORM = {
  '4-3-3':   { n:{GOL:1,ZAG:2,LAT:2,MEI:3,ATA:3}, meio:[1,2], atq: 1.5, def:-1.5, dica:'Três na frente: mais gols, dos dois lados' },
  '4-4-2':   { n:{GOL:1,ZAG:2,LAT:2,MEI:4,ATA:2}, meio:[2,2], atq: 0,   def: 0,   dica:'Equilibrada' },
  '4-2-3-1': { n:{GOL:1,ZAG:2,LAT:2,MEI:5,ATA:1}, meio:[2,3], atq: .5,  def:-.5,  dica:'Cinco meias e um atacante, com leve foco no ataque' },
  '4-5-1':   { n:{GOL:1,ZAG:2,LAT:2,MEI:5,ATA:1}, meio:[3,2], atq:-1.5, def: 1.5, dica:'Meio cheio e jogo fechado' },
  '4-2-4':   { n:{GOL:1,ZAG:2,LAT:2,MEI:2,ATA:4}, meio:[2],   atq: 3,   def:-3,   dica:'Quatro atacantes: tudo ou nada' },
  '3-5-2':   { n:{GOL:1,ZAG:3,LAT:0,MEI:5,ATA:2}, meio:[2,3], atq: .5,  def:-.5,  dica:'Três zagueiros e cinco meias, sem laterais' },
  '3-4-3':   { n:{GOL:1,ZAG:3,LAT:0,MEI:4,ATA:3}, meio:[2,2], atq: 2,   def:-2,   dica:'Três zagueiros e três atacantes, sem laterais, bem ofensiva' },
  '3-6-1':   { n:{GOL:1,ZAG:3,LAT:0,MEI:6,ATA:1}, meio:[3,3], atq:-1,   def: 1,   dica:'Três zagueiros e seis meias, sem laterais' },
  '5-3-2':   { n:{GOL:1,ZAG:3,LAT:2,MEI:3,ATA:2}, meio:[1,2], atq:-2,   def: 2,   dica:'Cinco na zaga e dois na frente' },
  '5-4-1':   { n:{GOL:1,ZAG:3,LAT:2,MEI:4,ATA:1}, meio:[2,2], atq:-3,   def: 3,   dica:'Cinco na zaga: retranca total, poucos gols' },
};
const ESTILOS = ['Pressão', 'Posse', 'Contra-ataque'];
// Cada estilo leva vantagem sobre um: Pressão > Posse > Contra-ataque > Pressão
const vence = (a, b) => ESTILOS[(ESTILOS.indexOf(a) + 1) % 3] === b;
const CPUS = ['Unidos da Laje','Real Boteco','Dínamo do Morro','Sereno FC','Lanterna Acesa','Estrela do Barro','Bola Murcha EC'];

const sorteia = a => a[Math.floor(Math.random() * a.length)];
const carta = (chave, l) => { const [clube, ano] = chave.split('|');
  return { chave: l[0] + '|' + chave, id: l[0], nome: l[1], pos: l[2], nota: l[3], jogos: l[4], gols: l[5], assist: l[6], total: l[7], clube, ano: +ano }; };

const novoTime = (nome, forma, estilo, cpu) => ({ nome, forma, estilo, cpu, elenco: [], banco: [], J:0, V:0, E:0, D:0, GP:0, GC:0, P:0 });
const vagas = (t, pos) => FORM[t.forma].n[pos] - t.elenco.filter(c => c.pos === pos).length;
const BANCO = 5;
const noBanco = t => t.cpu ? 0 : BANCO - t.banco.length; // lugares livres no banco. Só você tem banco
const cabe = (t, c, usados) => (vagas(t, c.pos) > 0 || noBanco(t) > 0) && !usados.has(c.chave) && ![...t.elenco, ...t.banco].some(x => x.id === c.id);
const contratar = (t, c) => (vagas(t, c.pos) > 0 ? t.elenco : t.banco).push(c); // primeiro completa o time titular
// Fora de posição: pos vira a do campo e a nota cai. nat e base guardam a posição e a nota de verdade.
const LINHA = ['ZAG', 'LAT', 'MEI', 'ATA'];
const PERDA = { 'MEI-ATA':5, 'ZAG-LAT':10, 'LAT-MEI':10, 'LAT-ATA':20, 'ZAG-MEI':25, 'ZAG-ATA':40 }; // em % da nota
const natural = c => c.nat || c.pos;
const perda = (c, pos) => PERDA[`${natural(c)}-${pos}`] ?? PERDA[`${pos}-${natural(c)}`] ?? 0;
function escalar(c, pos) {
  const nat = natural(c), base = c.base ?? c.nota; c.nota = Math.round(base * (1 - perda(c, pos) / 100)); c.pos = pos; delete c.nat; delete c.base;
  if (nat !== pos) { c.nat = nat; c.base = base; }
}
// Muda a formação com os mesmos onze: quem sobra numa posição vai para a que falta, do jeito que o time perde menos. Ninguém sai nem entra.
function mudarForma(t, forma) {
  t.forma = forma; t.elenco.forEach(c => escalar(c, natural(c)));
  const sobra = [], falta = [];
  for (const p of LINHA) { const l = t.elenco.filter(c => c.pos === p), n = FORM[forma].n[p]; sobra.push(...l.slice(n)); for (let i = l.length; i < n; i++) falta.push(p); }
  sobra.forEach((c, i) => escalar(c, falta[i]));
  // em vez de um atacante na zaga, um lateral fecha na zaga e os outros cobrem
  const l = t.elenco.filter(c => c.pos !== 'GOL');
  for (let mudou = true; mudou;) { mudou = false;
    for (const a of l) for (const b of l) if (perda(a, b.pos) + perda(b, a.pos) < perda(a, a.pos) + perda(b, b.pos)) { const p = a.pos; escalar(a, b.pos); escalar(b, p); mudou = true; } }
}
// Dois titulares trocam de posição entre si.
function trocarPosicao(t, x, y) { const [a, b] = [x, y].map(k => t.elenco.find(c => c.chave === k)), p = a.pos; escalar(a, b.pos); escalar(b, p); }
// O reserva entra no lugar, e na posição, de quem sai.
function substituir(t, sai, entra) {
  const i = t.elenco.findIndex(c => c.chave === sai), j = t.banco.findIndex(c => c.chave === entra), a = t.elenco[i], b = t.banco[j];
  escalar(b, a.pos); escalar(a, natural(a)); t.elenco[i] = b; t.banco[j] = a;
}


// Campeões do Brasileirão (com Taça Brasil e Robertão), da Copa do Brasil, da Libertadores ou da Copa do Mundo, no ano do título.
const CAMPEOES = new Set(`Athletico-PR 2001 2019|Atlético-MG 1971 2013 2014 2021|Bahia 1959 1988|Botafogo 1968 1995 2024|Corinthians 1990 1995 1998 1999 2002 2005 2009 2011 2012 2015 2017 2025|Coritiba 1985|Cruzeiro 1966 1976 1993 1996 1997 2000 2003 2013 2014 2017 2018|Flamengo 1980 1981 1982 1983 1990 1992 2006 2009 2013 2019 2020 2022 2024 2025 2026|Fluminense 1970 1984 2007 2010 2012 2023|Grêmio 1981 1983 1989 1994 1995 1996 1997 2001 2016 2017|Guarani 1978|Internacional 1975 1976 1979 1992 2006 2010|Juventude 1999|Palmeiras 1960 1967 1969 1972 1973 1993 1994 1998 1999 2012 2015 2016 2018 2020 2021 2022 2023 2026|Santos 1961 1962 1963 1964 1965 1968 2002 2004 2010 2011|Sport 1987 2008|São Paulo 1977 1986 1991 1992 1993 2005 2006 2007 2008 2023|Vasco 1974 1989 1997 1998 2000 2011
Alemanha 2014|Alemanha Ocidental 1954 1974 1990|Argentina 1978 1986 2022|Brasil 1958 1962 1970 1994 2002|Espanha 2010 2026|França 1998 2018|Inglaterra 1966|Itália 1982 2006|Uruguai 1950`.split(/[|\n]/).flatMap(l => { const [clube, anos] = l.split(/ (?=\d)(.*)/); return anos.split(' ').map(a => `${clube}|${a}`); }));
const QUEM = ['Todos', 'Só campeões'];
const elegiveis = (base, quem) => Object.keys(base).filter(k => quem !== QUEM[1] || CAMPEOES.has(k));
function sortearElenco(base, t, usados, quem, menos) {
  for (const q of [quem, QUEM[0]]) for (const chave of embaralha(elegiveis(base, q))) { // se nenhum campeão serve mais, vale a base toda
    if (chave === menos) continue;
    const l = base[chave].map(x => carta(chave, x));
    if (l.some(c => cabe(t, c, usados))) return { chave, cartas: l };
  }
}
function escolhaCpu(base, t, usados, quem) {
  if (t.elenco.length === 11) return reforcoCpu(base, t, usados, quem);
  const ops = sortearElenco(base, t, usados, quem).cartas.filter(c => cabe(t, c, usados));
  const c = sorteia(ops.slice(0, 2)); // às vezes erra a melhor opção
  t.elenco.push(c); usados.add(c.chave); return c;
}
// Enquanto você monta o banco, o computador troca o titular que mais ganha com o time sorteado. null se ninguém melhora.
function reforcoCpu(base, t, usados, quem) {
  const chave = sorteia(elegiveis(base, quem)), pior = p => t.elenco.filter(c => c.pos === p).sort((a, b) => a.nota - b.nota)[0];
  const [c] = base[chave].map(l => carta(chave, l)).filter(c => pior(c.pos) && c.nota > pior(c.pos).nota && !usados.has(c.chave) && !t.elenco.some(x => x.id === c.id)).sort((a, b) => (b.nota - pior(b.pos).nota) - (a.nota - pior(a.pos).nota));
  if (!c) return null;
  t.elenco[t.elenco.indexOf(pior(c.pos))] = c; usados.add(c.chave); return c;
}

const media = (t, pos) => { const l = t.elenco.filter(c => c.pos === pos); return l.reduce((s, c) => s + c.nota, 0) / l.length; };
// Sem laterais, os meias cobrem a parte deles no ataque e os zagueiros, na defesa.
const forca = t => { const m = p => media(t, p), f = FORM[t.forma], lat = f.n.LAT;
  return { atq: m('ATA')*.5 + m('MEI')*.35 + m(lat ? 'LAT' : 'MEI')*.15 + f.atq, def: m('GOL')*.3 + m('ZAG')*.4 + m(lat ? 'LAT' : 'ZAG')*.15 + m('MEI')*.15 + f.def }; };
const PARADAS = 3; // vezes que cada time pode mexer com a bola rolando, fora o intervalo
const retrato = t => JSON.stringify([t.forma, t.estilo, t.elenco.map(c => [c.chave, c.pos])]); // para saber se mudou alguma coisa
const geral = t => Math.round(t.elenco.reduce((s, c) => s + c.nota, 0) / t.elenco.length);

function poisson(l) { let k = 0, p = Math.random(); const L = Math.exp(-l); while (p > L) { k++; p *= Math.random(); } return k; }
const PESO = { ATA: 6, MEI: 3, LAT: .8, ZAG: .8, GOL: 0 };
function autor(t) {
  const w = t.elenco.map(c => PESO[c.pos] * Math.exp((c.nota - 75) / 12));
  let r = Math.random() * w.reduce((a, b) => a + b); return t.elenco.find((c, i) => (r -= w[i]) <= 0) || t.elenco.at(-1);
}
const esperado = (a, b, casa, neutro) => .5 * (neutro ? 1.02 : casa ? 1.12 : .92) * Math.exp((forca(a).atq - forca(b).def) / 16) * (vence(a.estilo, b.estilo) ? 1.2 : vence(b.estilo, a.estilo) ? .85 : 1);

// tempo = 0 ou 1. Devolve lances em ordem de minuto. Com de, só os que faltam depois desse minuto (o time mudou no meio do jogo).
function meioTempo(casa, fora, tempo, neutro, de = tempo * 45) {
  const falta = (tempo + 1) * 45 - de, ev = [], min = () => de + 1 + Math.floor(Math.random() * falta);
  [[casa, fora, true], [fora, casa, false]].forEach(([a, b, c]) => {
    for (let i = poisson(esperado(a, b, c, neutro) * falta / 45); i--;) ev.push({ min: min(), gol: true, casa: c, quem: autor(a).nome });
    for (let i = poisson(.9 * falta / 45); i--;) ev.push({ min: min(), gol: false, casa: c, quem: autor(a).nome, goleiro: b.elenco.find(x => x.pos === 'GOL').nome });
  });
  return ev.sort((x, y) => x.min - y.min);
}
function computar(casa, fora, gc, gf) {
  [[casa, gc, gf], [fora, gf, gc]].forEach(([t, p, c]) => { t.J++; t.GP += p; t.GC += c; if (p > c) { t.V++; t.P += 3; } else if (p === c) { t.E++; t.P++; } else t.D++; });
}
const conta = (ev, casa) => ev.filter(e => e.gol && e.casa === casa).length;
function jogoCpu(a, b, neutro) { const ev = [...meioTempo(a, b, 0, neutro), ...meioTempo(a, b, 1, neutro)]; const r = [conta(ev, true), conta(ev, false)]; computar(a, b, ...r); return r; }

function calendario(n) { // todos contra todos, ida e volta
  const l = [...Array(n).keys()], ida = [];
  for (let r = 0; r < n - 1; r++) {
    ida.push(Array.from({ length: n / 2 }, (_, i) => r % 2 ? [l[n-1-i], l[i]] : [l[i], l[n-1-i]]));
    l.splice(1, 0, l.pop());
  }
  return [...ida, ...ida.map(r => r.map(([a, b]) => [b, a]))];
}
const tabela = ts => [...ts].sort((a, b) => b.P - a.P || b.V - a.V || (b.GP - b.GC) - (a.GP - a.GC) || b.GP - a.GP);

// ---- Competições ----
const COMPS = {
  liga:        { nome:'Liga', dica:'14 rodadas em pontos corridos contra 7 times do computador, que escolhem os jogadores junto com você.' },
  nacional:    { nome:'Copa Nacional', times:16, dica:'Mata-mata com 15 times históricos do Brasil. Ida e volta, com final em jogo único.' },
  continental: { nome:'Copa Continental', times:32, dica:'No formato da Libertadores: 8 grupos, depois oitavas, quartas, semifinal e final única. Você enfrenta times históricos do Brasil e da América do Sul, como o Boca Juniors de 2007.' },
  selecoes:    { nome:'Copa das Seleções', times:32, dica:'Você monta o time só com jogadores de seleções que foram à Copa do Mundo, de 1950 a 2026. São 8 grupos em turno único e mata-mata em jogo único, contra seleções como o Brasil de 1970.' },
};
const neutro = S => S.comp === 'selecoes' || !!S.mata?.unico; // campo neutro
const embaralha = a => { a = [...a]; for (let i = a.length; i > 1;) { const j = Math.floor(Math.random() * i--); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// Melhor onze de um elenco histórico, sem os jogadores que você já levou. null se faltar posição.
function timeHistorico(chave, lista, usados) {
  const cartas = lista.map(l => carta(chave, l)).filter(c => !usados.has(c.chave));
  for (const f of embaralha(Object.keys(FORM))) {
    const t = novoTime(chave.replace('|', ' '), f, sorteia(ESTILOS), true);
    for (const c of cartas) if (cabe(t, c, usados)) t.elenco.push(c);
    if (t.elenco.length === 11) return t;
  }
  return null;
}
// n times fortes, um por clube. No modo campeões, primeiro os campeões, em qualquer ano, e depois quem chega perto deles
function historicos(base, usados, n, minimo, quem) {
  const clubes = new Set(), ts = [], ja = new Set();
  for (const [q, m] of quem === QUEM[1] ? [[quem, 85], [quem, 80], [QUEM[0], 82], [QUEM[0], minimo], [QUEM[0], 0]] : [[quem, minimo], [quem, 0]]) for (const k of embaralha(elegiveis(base, q))) {
    if (ts.length === n) return ts;
    if (ja.has(k) || q !== QUEM[1] && clubes.has(k.split('|')[0])) continue;
    const t = timeHistorico(k, base[k], usados);
    if (t && geral(t) >= m) { ts.push(t); ja.add(k); clubes.add(k.split('|')[0]); }
  }
  return ts;
}
// S = { comp, times, cal, rodada, grupos, mata }. Sozinho, times[0] é você; na sala online, os primeiros são as pessoas.
function iniciarCopa(S, base, fora, usados = new Set(S.times.flatMap(t => [...t.elenco, ...t.banco]).map(c => c.chave))) {
  const n = S.times.length;
  if (S.comp === 'nacional') {
    if (!S.so) S.times.push(...historicos(base, usados, (n > 16 ? 32 : 16) - n, 85, S.quem)); S.cal = []; // so: ninguém além de quem já está
    abrirFase(S, pares(embaralha([...S.times.keys()])));
  } else {
    const sel = S.comp === 'selecoes'; if (!sel && !S.so) S.times.push(...historicos(fora, usados, Math.min(S.quem === QUEM[1] ? 8 : 20, 32 - n), 80, S.quem));
    if (!S.so) S.times.push(...historicos(base, usados, 32 - S.times.length, sel ? 70 : 85, S.quem));
    const o = embaralha([...S.times.keys()]);
    S.grupos = Array.from({ length: o.length / 4 }, (_, g) => o.slice(g * 4, g * 4 + 4));
    S.cal = calendario(4).slice(0, sel ? 3 : 6).map(r => S.grupos.flatMap(g => r.map(([a, b]) => [g[a], g[b]])));
  }
}
const pares = l => l.reduce((r, x, i) => (i % 2 ? r.at(-1).push(x) : r.push([x]), r), []);
// Em cada par, o segundo decide em casa. A final, e todo o mata-mata das seleções, é em jogo único e campo neutro.
function abrirFase(S, ps) {
  const unico = ps.length === 1 || S.comp === 'selecoes';
  S.mata = { nome: { 16:'Dezesseis avos de final', 8:'Oitavas de final', 4:'Quartas de final', 2:'Semifinal', 1:'Final' }[ps.length], pares: ps, ida: null, unico };
  S.cal.push(ps); if (!unico) S.cal.push(ps.map(([a, b]) => [b, a]));
}
// Disputa de pênaltis entre a (casa) e b, batida por batida: { casa, quem, fez, como }. Para quando não dá mais para alcançar.
function penaltis(a, b) {
  const PESO = { ATA:30, MEI:22, LAT:8, ZAG:0, GOL:-200 }, fila = t => t.elenco.map(c => [c.nota + PESO[c.pos] + Math.random() * 15, c]).sort((x, y) => y[0] - x[0]).map(x => x[1]);
  const times = [a, b].map(t => ({ fila: fila(t), gol: t.elenco.find(c => c.pos === 'GOL').nome, n: 0, g: 0 })), l = [], primeiro = Math.random() < .5 ? 0 : 1;
  for (;;) for (const k of [primeiro, 1 - primeiro]) {
    const t = times[k], o = times[1 - k], fez = Math.random() < .76; l.push({ casa: k === 0, quem: t.fila[t.n % 11].nome, fez, como: fez ? '' : sorteia([`${o.gol} defende`, `${o.gol} defende`, 'na trave', 'para fora']) });
    t.n++; t.g += fez;
    const faltam = x => Math.max(0, 5 - x.n); if (t.n > 5 || o.n > 5 ? t.n === o.n && t.g !== o.g : t.g > o.g + faltam(o) || o.g > t.g + faltam(t)) return l;
  }
}
const gols = l => [true, false].map(c => l.filter(x => x.fez && x.casa === c).length);
// Pênaltis de cada jogo da rodada que terminou empatado no mata-mata (null nos outros). placares na ordem de S.cal[S.rodada].
function disputas(S, placares) {
  const m = S.mata; return S.cal[S.rodada].map(([a, b], i) => { const [x, y] = placares[i];
    return m && (m.unico ? x === y : m.ida && m.ida[i][0] + y === m.ida[i][1] + x) ? penaltis(S.times[a], S.times[b]) : null; });
}

const nomeFase = S => S.comp === 'liga' ? `Rodada ${S.rodada + 1}` : S.mata ? `${S.mata.nome}${S.mata.unico ? '' : S.mata.ida ? ', volta' : ', ida'}` : `Fase de grupos, rodada ${S.rodada + 1}`;
// Guarda os jogos das pessoas nesta rodada, para a sala de troféus: S.res = [[fase, [[a, b, gols a, gols b, pênaltis a?, b?]]]]. Chamar antes de avancar.
function anotar(S, placares, pens) {
  (S.res ??= []).push([nomeFase(S), S.cal[S.rodada].map(([a, b], i) => [a, b, ...placares[i], ...(pens?.[i] ? gols(pens[i]) : [])]).filter(([a, b]) => !S.times[a].cpu || !S.times[b].cpu)]);
}
const prep = m => m.pares.length > 8 ? 'nos' : m.pares.length > 2 ? 'nas' : 'na';
// Recebe os placares da rodada, na ordem de S.cal[S.rodada], e os pênaltis de disputas (sem eles, sorteia na hora). Devolve true quando a competição acaba.
// avisos[i] é o recado para o time i; quedas[i] = [onde caiu, recado]. recado e caiu são os do time 0.
function avancar(S, placares, pens = disputas(S, placares)) {
  S.avisos = {}; S.quedas ??= {}; const fim = passarFase(S, placares, pens);
  S.recado = S.avisos[0] || ''; S.caiu = S.quedas[0]?.[0]; return fim;
}
function passarFase(S, placares, pens) {
  S.rodada++;
  if (S.comp === 'liga') return S.rodada === S.cal.length;
  if (!S.mata) {
    if (S.rodada < S.cal.length) return false;
    const c = S.grupos.map(g => tabela(g.map(i => S.times[i])).slice(0, 2).map(t => S.times.indexOf(t)));
    S.times.forEach((_, i) => { if (c.some(g => g.includes(i))) S.avisos[i] = 'Você passou de fase.'; else S.quedas[i] = ['na fase de grupos', '']; });
    // primeiro de um grupo pega o segundo do vizinho e decide em casa
    const viz = c.length === 1 ? [[0, 0]] : pares([...c.keys()]); // com um grupo só, os dois fazem a final
    abrirFase(S, (c.length === 1 ? viz : [...viz.map(([p, s]) => [s, p]), ...viz]).map(([s, p]) => [c[s][1], c[p][0]]));
    return false;
  }
  const m = S.mata;
  if (!m.unico && !m.ida) { m.ida = placares; return false; }
  const venc = m.pares.map(([a, b], i) => {
    const [x, y] = placares[i], A = m.unico ? x : m.ida[i][0] + y, B = m.unico ? y : m.ida[i][1] + x;
    let w = A > B ? a : b, extra = '';
    if (A === B) { const g = gols(pens[i]), [p, q] = m.unico ? g : g.reverse(); w = p > q ? a : b; extra = ` nos pênaltis, por ${Math.max(p, q)} a ${Math.min(p, q)}`; }
const l = w === a ? b : a, onde = m.pares.length === 1 ? 'na final' : `${prep(m)} ${m.nome.toLowerCase()}`;
    S.avisos[w] = `Você passou por ${S.times[l].nome}${extra}.`; S.avisos[l] = `${S.times[w].nome} levou a melhor${extra}.`; S.quedas[l] = [onde, S.avisos[l]];
    return w;
  });
  if (venc.length === 1) { S.campeao = venc[0]; return true; }
  abrirFase(S, pares(venc)); return false;
}
// Você caiu: simula o resto para saber quem é campeão.
function terminar(S) { const rec = S.recado; while (!avancar(S, S.cal[S.rodada].map(([a, b]) => jogoCpu(S.times[a], S.times[b], neutro(S))))); S.recado = rec; }

if (typeof module !== 'undefined') module.exports = { CAMPEOES, QUEM, elegiveis, embaralha, FORM, ESTILOS, CPUS, vence, novoTime, sortearElenco, escolhaCpu, cabe, contratar, mudarForma, substituir, trocarPosicao, natural, perda, BANCO, vagas, forca, geral, meioTempo, conta, computar, jogoCpu, calendario, tabela, sorteia, COMPS, iniciarCopa, avancar, terminar, historicos, carta, escalar, disputas, gols, PARADAS, retrato, anotar, neutro };
