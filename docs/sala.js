// Regras da sala com amigos, sem tela nem rede. Qualquer aparelho da sala pode calcular o próximo passo.
// E (guardado no banco) = { n, fase, cfg:{comp,modo}, dono, desde, prazo, S, ult, jogo }. n conta os campeonatos da sala.
// Cada pessoa guarda o próprio time em dados = { n, forma, estilo, e:[[chave,pos]], b:[[chave,pos]], k:[chaves], sorteio, trocas, pronto }.
const TEMPO = { largada: 2500, meio: 24000, intervalo: 60000, rodada: 120000, fim: 6000, batida: 1600, aviso: 2800, parada: 30000, vez: 60000, ausente: 5000 };
const CORES_AMIGOS = [['#b4532f','#ffe14d'],['#0a5cb8','#ffffff'],['#d5202b','#ffffff'],['#0b7a3b','#ffe14d'],['#5a2d91','#ffffff'],['#111111','#ffe14d'],['#ffffff','#d5202b'],['#e07b1a','#111111'],['#7cc4ee','#0b2350'],['#f5c400','#0a4a9e'],['#7d1535','#7cc4ee'],['#0f6b70','#ffffff'],['#ffffff','#0a4a9e'],['#d64f8c','#111111'],['#58431f','#ffffff'],['#9acb3c','#111111']];
const GRUPO = 11 + BANCO;

const acharCarta = (chave, base, fora) => { const [id, clube, ano] = chave.split('|'), k = clube + '|' + ano; return carta(k, (base[k] || fora[k]).find(x => String(x[0]) === id)); };
const abrirCartas = (l, base, fora) => l.map(([chave, pos]) => { const c = acharCarta(chave, base, fora); escalar(c, pos); return c; });
const fecharCartas = l => l.map(c => [c.chave, c.pos]);
const PONTOS = ['J', 'V', 'E', 'D', 'GP', 'GC', 'P'];
const completo = (d, n) => d?.n === n && d.e.length + d.b.length === GRUPO;

function abrirTime(d, nome, cpu, base, fora) { return Object.assign(novoTime(nome, d.forma, d.estilo, cpu), { elenco: abrirCartas(d.e, base, fora), banco: abrirCartas(d.b || [], base, fora) }); }
const fecharTime = t => ({ forma: t.forma, estilo: t.estilo, e: fecharCartas(t.elenco), b: fecharCartas(t.banco) });

// Estado compacto -> S do motor. O time de cada pessoa vem dos dados dela; pad é o que a sala completou por quem não terminou.
function abrirSala(E, jogs, base, fora) {
  return { ...structuredClone(E.S), times: E.S.times.map((t, i) => {
    const j = t.h && jogs.find(x => x.id === t.h), d = !t.h ? t : completo(j?.dados, E.n) ? j.dados : t.pad;
    const r = abrirTime(d, t.nome, !t.h, base, fora); if (t.h) { r.h = t.h; r.cor = CORES_AMIGOS[i % CORES_AMIGOS.length]; if (t.pad) r.pad = t.pad; } PONTOS.forEach(k => { r[k] = t[k]; }); return r; }) };
}
const fecharSala = S => ({ ...S, times: S.times.map(t => ({ nome: t.nome, ...(t.h ? { h: t.h, pad: t.pad } : fecharTime(t)), ...Object.fromEntries(PONTOS.map(k => [k, t[k]])) })) });

const novaSala = (comp, modo) => ({ n: 1, fase: 'sala', cfg: { comp, modo } });
const comecarEscolha = (E, agora) => ({ n: E.n, fase: 'escolha', cfg: E.cfg, dono: E.dono, desde: agora });
const outraVez = E => ({ n: E.n + 1, fase: 'sala', cfg: E.cfg, dono: E.dono });

// Draft: E = { ..., fase:'draft', ordem:[pessoas na ordem sorteada], formas, picks:[chaves], desde, prazo }. A ordem vai e volta: quem escolhe por último numa volta abre a seguinte.
// O id da carta é o da pessoa, igual em todos os anos: quem foi escolhido num ano não vale em nenhum outro.
const JEITO = ['Sorteio', 'Draft'];
const ADV = ['Completar com computador', 'Só amigos'];
const CABEM = { nacional: [2, 4, 8, 16, 32], continental: [4, 8, 16, 32], selecoes: [4, 8, 16, 32] }; // com quantas pessoas a copa fecha sem o computador
const soAmigos = (cfg, n) => cfg.adv === ADV[1] && (CABEM[cfg.comp]?.includes(n) ?? n > 1);
const comecarDraft = (E, jogs, agora) => ({ n: E.n, fase: 'draft', cfg: E.cfg, dono: E.dono, desde: agora, prazo: agora + TEMPO.vez, ordem: embaralha(jogs.map(j => j.id)), picks: [], formas: Object.fromEntries(jogs.map(j => [j.id, j.dados?.n === E.n ? j.dados.forma : '4-3-3'])) });
const vezDe = (E, k = E.picks.length) => { const n = E.ordem.length, i = k % n; return E.ordem[Math.floor(k / n) % 2 ? n - 1 - i : i]; };
const pessoaDe = chave => chave.split('|')[0];
function timeDraft(E, j, base) { const t = novoTime(j.nome, E.formas[j.id], 'Posse', false); E.picks.forEach((k, i) => { if (vezDe(E, i) === j.id) contratar(t, acharCarta(k, base)); }); return t; }
const levados = E => new Map(E.picks.map((k, i) => [pessoaDe(k), vezDe(E, i)]));
// O estado depois da escolha, ou null se não pode: não é a vez, já levaram a pessoa ou não há vaga.
function escolherDraft(E, jogs, id, chave, agora, base, fora) {
  if (E.pausada || vezDe(E) !== id || levados(E).has(pessoaDe(chave)) || !cabe(timeDraft(E, jogs.find(j => j.id === id), base), acharCarta(chave, base), new Set())) return null;
  const novo = { ...E, picks: [...E.picks, chave], desde: agora, prazo: agora + TEMPO.vez };
  return novo.picks.length < E.ordem.length * GRUPO ? novo : montarCampeonato(novo, jogs, agora, base, fora);
}
// Acabou o tempo ou a pessoa saiu: o computador escolhe um dos melhores para as vagas dela.
function draftSozinho(E, jogs, agora, base, fora) {
  const id = vezDe(E), t = timeDraft(E, jogs.find(j => j.id === id), base), ja = levados(E); let l = [];
  for (const q of [E.cfg.quem, QUEM[0]]) if (!l.length) l = elegiveis(base, q).flatMap(k => base[k].map(x => carta(k, x))).filter(c => !ja.has(String(c.id)) && cabe(t, c, new Set()) && (t.elenco.length === 11 || vagas(t, c.pos)));
  return escolherDraft(E, jogs, id, sorteia(l.sort((a, b) => b.nota - a.nota).slice(0, 20)).chave, agora, base, fora);
}

// Campeonato pausado: E.pausada = { quem }. Vale antes de cada rodada e no draft. Ninguém anda até alguém continuar, nem que leve dias.
const pausarSala = (E, id) => E.pausada || !['rodada', 'draft'].includes(E.fase) ? null : { ...E, pausada: { quem: id } };
// Na volta o tempo começa inteiro e todos confirmam de novo que estão prontos.
const continuarSala = (E, agora) => { if (!E.pausada) return null; const { pausada, ...r } = E; return { ...r, desde: agora, prazo: agora + (E.fase === 'draft' ? TEMPO.vez : TEMPO.rodada), voltas: (E.voltas || 0) + 1 }; };
const marcaDe = E => `${E.n}-${E.S.rodada}${E.fase === 'rodada' ? 'a' : 'b'}${E.voltas || ''}`;

// Todos escolheram (ou alguém mandou seguir): completa quem falta, chama o computador e monta a tabela.
function montarCampeonato(E, jogs, agora, base, fora) {
  const ja = E.picks && levados(E), usados = new Set(ja ? [base, fora].flatMap(b => Object.keys(b).flatMap(k => b[k].filter(x => ja.has(String(x[0]))).map(x => x[0] + '|' + k))) : jogs.flatMap(j => j.dados?.n === E.n ? j.dados.k : []));
  const so = soAmigos(E.cfg, jogs.length), S = { comp: E.cfg.comp, quem: E.cfg.quem, so, rodada: 0, times: jogs.map(j => {
    if (ja) { const t = timeDraft(E, j, base); t.h = j.id; t.pad = fecharTime(t); return t; }
    const ok = completo(j.dados, E.n), d = j.dados?.n === E.n ? j.dados : { forma: '4-3-3', estilo: 'Posse', e: [], b: [] }, t = abrirTime(d, j.nome, false, base, fora); t.h = j.id;
    while (t.elenco.length + t.banco.length < GRUPO) { const c = sorteia(sortearElenco(base, t, usados, E.cfg.quem).cartas.filter(c => cabe(t, c, usados)).slice(0, 4)); contratar(t, c); usados.add(c.chave); }
    if (!ok) t.pad = fecharTime(t); return t; }) };
  if (S.comp === 'liga') {
    const n = S.times.length, total = so ? n + n % 2 : Math.max(8, n + n % 2);
    if (!so) CPUS.slice(0, total - n).forEach(nome => { const t = novoTime(nome, sorteia(Object.keys(FORM)), sorteia(ESTILOS), true); for (let i = 0; i < GRUPO; i++) escolhaCpu(base, t, usados, E.cfg.quem); S.times.push(t); });
    S.cal = calendario(total); if (total > 10) S.cal = S.cal.slice(0, total - 1); // com muita gente, só um turno
    if (so) S.cal = S.cal.map(r => r.filter(p => p.every(i => i < n))); // número ímpar: um folga por rodada
  } else iniciarCopa(S, base, fora, ja ? usados : undefined);
  return { n: E.n, fase: 'rodada', cfg: E.cfg, dono: E.dono, prazo: agora + TEMPO.rodada, S: fecharSala(S) };
}

const pessoasEmCampo = E => E.S.cal[E.S.rodada].flat().filter(i => E.S.times[i].h);
// Quem a sala ainda espera nesta etapa: joga a rodada, não confirmou e está com a página aberta.
function faltam(E, jogs, sumidos) {
  if (E.fase === 'escolha') return jogs.filter(j => !completo(j.dados, E.n)).map(j => j.id);
  const marca = marcaDe(E);
  return pessoasEmCampo(E).map(i => E.S.times[i].h).filter(h => !sumidos.includes(h) && jogs.find(j => j.id === h)?.dados?.pronto !== marca);
}
const estiloDe = t => t.cpu && Math.random() > .7 ? sorteia(ESTILOS) : t.estilo;

function jogarTempo(E, jogs, tempo, agora, base, fora) {
  const S = abrirSala(E, jogs, base, fora), antes = E.jogo;
  const est = S.cal[S.rodada].map(([a, b], i) => [a, b].map((x, k) => tempo && S.times[x].cpu ? antes.est[i][k] : estiloDe(S.times[x])));
  const ev = S.cal[S.rodada].map(([a, b], i) => { const l = meioTempo({ ...S.times[a], estilo: est[i][0] }, { ...S.times[b], estilo: est[i][1] }, tempo, neutro(S));
    return [...(antes?.ev[i] || []), ...(S.times[a].h || S.times[b].h ? l : l.filter(e => e.gol).map(({ min, casa, gol }) => ({ min, casa, gol })))]; });
  // nos jogos só do computador basta o resultado de cada batida
  const pens = tempo ? disputas(S, ev.map(l => [conta(l, true), conta(l, false)])).map((l, i) => l && !S.cal[S.rodada][i].some(x => S.times[x].h) ? l.map(({ casa, fez }) => ({ casa, fez })) : l) : null;
  return { ...E, fase: 'jogo', prazo: null, jogo: { tempo, ini: agora + (tempo ? 800 : TEMPO.largada), est, ev, pens, paradas: antes?.paradas || {} } };
}
function encerrarRodada(E, jogs, agora, base, fora) {
  const S = abrirSala(E, jogs, base, fora), jogos = S.cal[S.rodada], pl = E.jogo.ev.map(ev => [conta(ev, true), conta(ev, false)]);
  jogos.forEach(([a, b], i) => computar(S.times[a], S.times[b], ...pl[i]));
  if (S.grupos && !S.mata) S.finais = S.grupos.map(g => tabela(g.map(i => S.times[i])).map(t => [S.times.indexOf(t), t.P]));
  const ult = jogos.map((p, i) => [...p, ...pl[i], ...(E.jogo.pens?.[i] ? gols(E.jogo.pens[i]) : [])]); anotar(S, pl, E.jogo.pens); let fim = avancar(S, pl, E.jogo.pens || undefined);
  if (!fim && S.comp !== 'liga' && S.times.every((t, i) => !t.h || S.quedas[i])) { const av = S.avisos; terminar(S); S.avisos = av; fim = true; }
  return { n: E.n, fase: fim ? 'fim' : 'rodada', cfg: E.cfg, dono: E.dono, prazo: fim ? null : agora + TEMPO.rodada, S: fecharSala(S), ult };
}
// Parada: o relógio de todos congela de pausa.desde até pausa.ate. desde fica um pouco à frente, para o aviso chegar a todos antes.
// jogo.paradas conta as mexidas de cada time: { índice: vezes }.
const apitoDe = jogo => jogo.ini + TEMPO.meio + (jogo.pausa ? jogo.pausa.ate - jogo.pausa.desde : 0);
const parado = (jogo, agora) => !!jogo.pausa && agora < jogo.pausa.ate;
function pararJogo(E, id, tempo, agora) {
  const jogo = E.jogo, i = E.S.times.findIndex(t => t.h === id), p = jogo.pausa;
  if (jogo.tempo !== tempo || (jogo.paradas?.[i] || 0) >= PARADAS) return null;
  if (parado(jogo, agora)) return { ...E, jogo: { ...jogo, pausa: { ...p, quem: [...new Set([...p.quem, id])], ate: Math.max(p.ate, Math.min(p.desde + 2 * TEMPO.parada, agora + TEMPO.parada)) } } };
  const desde = agora + TEMPO.aviso; if (minutoDe(jogo, desde) >= tempo * 45 + 44) return null;
  // desconta a parada anterior do relógio e começa outra
  return { ...E, jogo: { ...jogo, ini: apitoDe(jogo) - TEMPO.meio, pausa: { desde, ate: desde + TEMPO.parada, quem: [id] } } };
}
// A pessoa terminou de mexer. Se mudou o time, o resto do jogo dela é sorteado de novo a partir do minuto parado.
function voltarJogo(E, jogs, id, tempo, mudou, agora, base, fora) {
  if (E.jogo.tempo !== tempo || !E.jogo.pausa?.quem.includes(id)) return null;
  const p = E.jogo.pausa, m = minutoDe(E.jogo, agora < p.ate ? p.desde : agora + TEMPO.aviso), quem = p.quem.filter(h => h !== id), jogo = { ...E.jogo };
  if (agora < p.ate) jogo.pausa = { ...p, quem, ate: Math.max(quem.length ? p.ate : 0, Math.max(agora, p.desde) + 1500) }; else jogo.pausa = { ...p, quem };
  if (mudou && m < (tempo + 1) * 45) {
    const S = abrirSala(E, jogs, base, fora), i = S.times.findIndex(t => t.h === id), k = S.cal[S.rodada].findIndex(x => x.includes(i)), [a, b] = S.cal[S.rodada][k];
    jogo.est = jogo.est.map((e, x) => x === k ? e.map((v, y) => [a, b][y] === i ? S.times[i].estilo : v) : e);
    jogo.ev = jogo.ev.map((l, x) => x === k ? [...l.filter(e => e.min <= m), ...meioTempo({ ...S.times[a], estilo: jogo.est[k][0] }, { ...S.times[b], estilo: jogo.est[k][1] }, tempo, neutro(S), m)] : l);
    if (tempo) { const novos = disputas(S, jogo.ev.map(l => [conta(l, true), conta(l, false)])); jogo.pens = jogo.pens.map((l, x) => x === k ? novos[k] : l); }
    jogo.paradas = { ...jogo.paradas, [i]: (jogo.paradas?.[i] || 0) + 1 };
  }
  return { ...E, jogo };
}
// Batidas de pênalti já mostradas, e quantas a sala inteira espera.
const passosSala = E => Math.max(0, ...(E.jogo.pens || []).map((l, i) => l && E.S.cal[E.S.rodada][i].some(x => E.S.times[x].h) ? l.length : 0));
const batidaDe = (E, agora) => Math.max(0, Math.min(passosSala(E), Math.floor((agora - apitoDe(E.jogo) - TEMPO.batida) / TEMPO.batida)));
// O próximo estado da sala, ou null se ainda não é hora.
function proximoPasso(E, jogs, sumidos, agora, base, fora) {
  if (E.pausada) return null;
  if (E.fase === 'draft') return agora < E.prazo && !(sumidos.includes(vezDe(E)) && agora > E.desde + TEMPO.ausente) ? null : draftSozinho(E, jogs, agora, base, fora);
  if (E.fase === 'escolha') return faltam(E, jogs, []).length ? null : montarCampeonato(E, jogs, agora, base, fora);
  if (E.fase === 'rodada') return faltam(E, jogs, sumidos).length && agora < E.prazo ? null : jogarTempo(E, jogs, 0, agora, base, fora);
  if (E.fase !== 'jogo') return null;
  const apito = apitoDe(E.jogo);
  if (E.jogo.tempo) return agora < apito + TEMPO.fim + passosSala(E) * TEMPO.batida ? null : encerrarRodada(E, jogs, agora, base, fora);
  return agora < apito + 1500 || (faltam(E, jogs, sumidos).length && agora < apito + TEMPO.intervalo) ? null : jogarTempo(E, jogs, 1, agora, base, fora);
}
const minutoDe = (jogo, agora, p = jogo.pausa) => jogo.tempo * 45 + Math.max(0, Math.min(45, Math.floor(((p && agora > p.desde ? Math.max(p.desde, agora - (p.ate - p.desde)) : agora) - jogo.ini) / TEMPO.meio * 45)));

if (typeof module !== 'undefined') module.exports = { TEMPO, novaSala, comecarEscolha, outraVez, montarCampeonato, proximoPasso, faltam, abrirSala, fecharTime, abrirTime, completo, minutoDe, batidaDe, passosSala, apitoDe, parado, pararJogo, voltarJogo, ADV, CABEM, pausarSala, continuarSala, marcaDe, comecarDraft, vezDe, escolherDraft, timeDraft, levados };
