// Sala com amigos: cria, entra e mantém a tela igual ao que está guardado no banco.
window.TerraoOnline = T => {
  const { TELAS, ACOES, base, fora, sel, janela, camisa, campo, botoes, dicaQuem, esc } = T, CFG = window.TERRAO, GUARDA = 'terrao-sala', PARADAS_SALAS = 'terrao-salas'; // a sala aberta agora, e as que você deixou no meio para continuar depois
  let eu = null;     // { codigo, id, segredo }
  let st = null;     // { E, passo, versao, jogs, sumidos, dif }
  let meu = null;    // { n, time, sorteio, trocas, pronto }: o que você está mexendo agora
  let erro = '', aviso = '', nomeEntrada = '', semRede = false, fila = Promise.resolve(), sujo = false, passando = false, desenho = '', vez = 0;
  const ERROS = { nao_existe:'Não achei essa sala. Confira o código.', comecou:'Esse campeonato já começou. Peça para o dono abrir outro.', cheia:'A sala já tem 32 pessoas.', lotado:'Muitas salas abertas agora. Tente mais tarde.', fora:'Você não está mais nesta sala.' };
  const rpc = async (nome, corpo) => { const r = await fetch(`${CFG.url}/rest/v1/rpc/terrao_${nome}`, { method:'POST', headers:{ 'content-type':'application/json', apikey: CFG.chave }, body: JSON.stringify(corpo) }); if (!r.ok) throw Error(r.status); return r.json(); };
  const quem = () => ({ p_codigo: eu.codigo, p_id: eu.id, p_segredo: eu.segredo });
  const agora = () => Date.now() + st.dif;
  const nome = id => st.jogs.find(j => j.id === id)?.nome || '?';
  const lista = l => l.length > 3 && isNaN(l[0]) ? `${l.slice(0, 3).join(', ')} e mais ${l.length - 3}` : l.join(', ').replace(/, ([^,]*)$/, ' e $1');
  const guardar = () => { try { eu ? localStorage.setItem(GUARDA, JSON.stringify(eu)) : localStorage.removeItem(GUARDA); } catch {} };

  const salasParadas = () => { try { return JSON.parse(localStorage.getItem(PARADAS_SALAS)) || []; } catch { return []; } };
  const guardarParadas = l => { try { localStorage.setItem(PARADAS_SALAS, JSON.stringify(l)); } catch {} };
  const esquecer = codigo => guardarParadas(salasParadas().filter(s => s.codigo !== codigo));

  const dados = () => ({ n: meu.n, ...fecharTime(meu.time), k: [...meu.time.elenco, ...meu.time.banco].map(c => c.chave), sorteio: meu.sorteio?.chave || null, trocas: meu.trocas, pronto: meu.pronto || null });
  const jogs = () => meu ? st.jogs.map(j => j.id === eu.id ? { ...j, dados: dados() } : j) : st.jogs; // o seu vem daqui, que é mais novo
  const usados = () => new Set(st.jogs.filter(j => j.dados?.n === st.E.n).flatMap(j => j.dados.k).concat(meu ? dados().k : []));
  const elencos = () => st.E.cfg.comp === 'selecoes' ? sel : base;
  const sortear = menos => { meu.sorteio = sortearElenco(elencos(), meu.time, usados(), st.E.cfg.quem, menos); };
  const inicioDados = () => ({ n: st.E.n, time: novoTime(nome(eu.id), '4-3-3', 'Posse', false), trocas: 3 });

  function carregarMeu() {
    const j = st.jogs.find(j => j.id === eu.id), d = j.dados, t = st.E.S?.times.find(t => t.h === eu.id);
    if (d?.n === st.E.n && !(t?.pad && !completo(d, st.E.n))) {
      meu = { n: d.n, time: abrirTime(d, j.nome, false, elencos(), fora), trocas: d.trocas, pronto: d.pronto };
      if (d.sorteio) { const [clube, ano] = d.sorteio.split('|'), k = `${clube}|${ano}`; if (elencos()[k]) meu.sorteio = { chave: k, cartas: elencos()[k].map(l => carta(k, l)) }; }
    } else if (t?.pad) meu = { n: st.E.n, time: abrirTime(t.pad, j.nome, false, elencos(), fora), trocas: 0 };
    else meu = inicioDados();
  }
  // Gravações vão uma por vez, na ordem dos toques: assim uma antiga nunca passa por cima de uma nova.
  const naFila = f => fila = fila.then(f).catch(console.error);
  function enviar() {
    if (sujo) return; sujo = true; const minha = eu;
    naFila(async () => { while (sujo && eu === minha) { sujo = false; try { await rpc('gravar', { ...quem(), p_dados: dados() }); semRede = false; } catch { sujo = true; semRede = true; contar(); await new Promise(r => setTimeout(r, 2000)); } } puxar(); });
  }
  let puxando = false;
  async function puxar() {
    if (!eu || puxando) return; puxando = true; const minha = eu;
    try {
      const t0 = Date.now(), r = await rpc('ler', { ...quem(), p_versao: st?.versao ?? -1 }), t1 = Date.now(); if (eu !== minha) return;
      if (r.erro) { erro = ERROS[r.erro]; esquecer(eu.codigo); return fechar(); }
      const antes = st; st = { ...(st || {}), versao: r.versao, sumidos: r.sumidos, ...(antes && antes.ida <= t1 - t0 ? {} : { ida: t1 - t0, dif: r.agora - (t0 + t1) / 2 }) }; semRede = false; // acerta a hora pela consulta mais rápida: é a mais exata, e o relógio não treme
      if (r.estado && r.passo >= (antes?.passo ?? 0)) {
        if (antes?.E?.fase === 'escolha' && antes.E.n === r.estado.n) r.jogadores.forEach(j => { const v = antes.jogs.find(x => x.id === j.id); if (j.id !== eu.id && j.dados.n === r.estado.n && j.dados.k.length > (v?.dados?.n === j.dados.n ? v.dados.k.length : 0)) { const c = acharCarta(j.dados.k.find(k => !v?.dados?.k?.includes(k)) || j.dados.k[0], elencos(), fora); aviso = `${j.nome} levou ${c.nome} (${c.clube} ${c.ano}).`; } });
        Object.assign(st, { E: r.estado, passo: r.passo, jogs: r.jogadores });
        if (!meu || meu.n !== st.E.n || (st.E.S && ['escolha', 'draft'].includes(antes?.E?.fase))) { carregarMeu(); aviso = ''; }
      }
      if (st.E.fase === 'escolha' && !completo(dados(), st.E.n) && !(meu.sorteio && meu.sorteio.cartas.some(c => cabe(meu.time, c, usados())))) { if (meu.sorteio) aviso = 'Levaram todos os que serviam. Saiu outro time.'; sortear(); enviar(); }
      ver(); passar();
    } catch (e) { semRede = true; if (!(e instanceof TypeError) && !/^\d+$/.test(e.message)) console.error(e); ver(); } finally { puxando = false; }
  }
  // Qualquer aparelho pode passar a sala adiante; o banco aceita só o primeiro.
  async function passar() {
    if (passando || !st?.E) return; const passo = st.passo, prox = () => proximoPasso(st.E, jogs(), st.sumidos, agora(), elencos(), fora);
    if (!prox()) return; passando = true;
    try {
      if (st.E.dono !== eu.id) { await new Promise(r => setTimeout(r, 300 + Math.random() * 900)); if (!eu || st.passo !== passo) return; }
      const novo = prox(); if (novo) await rpc('avancar', { ...quem(), p_passo: passo, p_estado: novo });
    } catch { semRede = true; } finally { passando = false; }
    puxar();
  }
  // Ordem do dono da sala: espera a anterior terminar e parte sempre do estado que o banco tem agora.
  const recarregar = async () => { while (puxando) await new Promise(r => setTimeout(r, 40)); if (eu && st) { st.versao = -1; await puxar(); } };
  const mandar = (fase, f) => naFila(async () => { for (let i = 0; i < 6 && eu && st.E.fase === fase; i++) {
    const novo = f(st.E); if (!novo) return ver(); let r = {}; try { r = await rpc('avancar', { ...quem(), p_passo: st.passo, p_estado: novo }); } catch { semRede = true; contar(); }
    await recarregar(); if (r.ok) return; } });

  // Você parou o jogo e está mexendo: as mudanças só vão para a sala quando voltar.
  const mexendo = () => st?.E?.fase === 'jogo' && st.E.jogo.pausa?.quem.includes(eu.id) && parado(st.E.jogo, agora());
  let antes = null, voltando = false;
  const voltarSala = () => { if (voltando) return; voltando = true; const tempo = st.E.jogo.tempo, mudou = antes !== null && retrato(meu.time) !== antes; antes = null; if (mudou) enviar();
    mandar('jogo', E => voltarJogo(E, jogs(), eu.id, tempo, mudou, agora(), elencos(), fora)).then(() => { voltando = false; if (eu) ver(); }); ver(); };

  // Monta o J que as telas do jogo já sabem desenhar, do seu ponto de vista.
  function ver() {
    if (!st?.E) return; const E = st.E, js = jogs(), comum = { online: botao, comp: E.cfg.comp, modo: E.cfg.modo, trocas: meu.trocas, aviso, cal: [], situacao: `Sala ${eu.codigo}` };
    let J, topo = false;
    if (E.fase === 'sala') J = { ...comum, fase: 'sala', times: [meu.time], eu: 0 };
    else if (E.fase === 'draft') { meu.time = timeDraft(E, st.jogs.find(j => j.id === eu.id), elencos()); J = { ...comum, fase: 'draft', times: [meu.time], eu: 0, situacao: `Escolha ${Math.floor(E.picks.length / E.ordem.length) + 1} de ${GRUPO}, sala ${eu.codigo}` }; }
    else if (E.fase === 'escolha') { const pronto = completo(dados(), E.n);
      J = { ...comum, fase: pronto ? 'espera' : 'escolha', times: js.map(j => j.id === eu.id ? meu.time : { elenco: (j.dados?.n === E.n ? j.dados.k : []).map(chave => ({ chave })), banco: [] }), eu: js.findIndex(j => j.id === eu.id), sorteio: meu.sorteio, situacao: `Escolha ${Math.min(GRUPO, dados().k.length + 1)} de ${GRUPO}, sala ${eu.codigo}` };
    } else {
      const S = abrirSala(E, js, elencos(), fora), i = S.times.findIndex(t => t.h === eu.id); if (i < 0) return; meu.time.cor = S.times[i].cor; PONTOS.forEach(k => { meu.time[k] = S.times[i][k]; }); S.times[i] = meu.time;
      const meus = S.finais?.find(g => g.some(x => x[0] === i)), rod = S.cal[S.rodada], em = rod && rod.some(p => p.includes(i)), g = S.grupos && !S.mata && S.grupos.find(g => g.includes(i));
      J = { ...comum, ...S, fase: E.fase, eu: i, turma: st.jogs.filter(j => j.id !== eu.id).map(j => j.nome), recado: S.avisos?.[i] || '', caiu: S.quedas?.[i]?.[0], finalGrupo: meus?.map(([x, P]) => [S.times[x].nome, x === i, P]), ultimos: E.ult && E.ult.filter(([a]) => !g || g.includes(a)).map(([a, b, x, y, p, q]) => `${S.times[a].nome} ${x} x ${y} ${S.times[b].nome}${p === undefined ? '' : ` (${p} x ${q} nos pênaltis)`}`) };
      if (E.fase === 'fim') { J.recado = S.quedas?.[i]?.[1] || ''; }
      if (E.fase === 'rodada' && !em) J.fase = 'plateia';
      if (E.fase === 'jogo') { let k = rod.findIndex(p => p.includes(i)); if (k < 0) k = rod.findIndex(p => p.some(x => S.times[x].h)); const [a, b] = rod[k]; J.jogo = { a, b, tempo: E.jogo.tempo, min: minutoDe(E.jogo, agora()), pens: E.jogo.pens, bat: batidaDe(E, agora()), ev: E.jogo.ev[k], outros: E.jogo.ev.map((e, x) => x === k ? null : e), estA: E.jogo.est[k][0], estB: E.jogo.est[k][1], paradas: E.jogo.paradas?.[i], pausa: mexendo() && !voltando };
        if (J.jogo.pausa) antes ??= retrato(meu.time); else if (!voltando) antes = null; if (!J.jogo.pausa && parado(E.jogo, agora())) J.jogo.parou = lista(E.jogo.pausa.quem.filter(h => h !== eu.id).map(nome)); }
      J.situacao = `${J.comp === 'liga' ? `Rodada ${Math.min(S.rodada + 1, S.cal.length)} de ${S.cal.length}` : COMPS[J.comp].nome}, sala ${eu.codigo}`;
    }
    if (E.pausada) J.fase = 'pausada';
    const tela = `${E.n}${J.fase}${E.fase === 'jogo' ? `${E.S.rodada}t${E.jogo.tempo}` : E.fase === 'draft' ? '' : st.passo}${J.fase === 'escolha' ? dados().k.length : ''}`; topo = tela !== desenho; desenho = tela;
    T.J = J; T.mostrar(topo); T.novo.hidden = false; T.novo.textContent = 'Sair'; contar();
  }
  const prazoAtual = () => st.E.pausada ? null : st.E.fase === 'rodada' || st.E.fase === 'draft' ? st.E.prazo : st.E.fase !== 'jogo' ? null : parado(st.E.jogo, agora()) ? st.E.jogo.pausa.ate - (mexendo() ? 2000 : 0) : !st.E.jogo.tempo ? apitoDe(st.E.jogo) + TEMPO.intervalo : null;
  const contar = () => { const e = document.getElementById('conta'), p = st?.E && prazoAtual(); if (e && p) e.textContent = Math.max(0, Math.ceil((p - agora()) / 1000)); const r = document.getElementById('rede'); if (r) r.hidden = !semRede; };
  const marca = () => marcaDe(st.E);
  function espera() { const f = faltam(st.E, jogs(), st.sumidos).filter(h => h !== eu.id).map(nome); return `<p class="obs">${f.length ? `Esperando ${esc(lista(f))}. ` : ''}Começa sozinho em <b id="conta"></b> segundos.</p>${st.E.fase === 'rodada' ? botaoPausa : ''}`; }
  const botaoPausa = '<div class="linha"><button data-a="pausarSala">Pausar para todos e continuar depois</button></div>';
  // Substitui os botões de seguir do jogo sozinho.
  function botao(acao) {
    if (acao === 'encerrar') return '<p>Fim de jogo. A próxima etapa já vem.</p>';
    if (acao === 'novo') return st.E.dono === eu.id ? '<button class="sim" data-a="outra">Outro campeonato com a turma</button>' : `<p>${esc(nome(st.E.dono))} pode abrir outro campeonato nesta mesma sala.</p>`;
    const ok = meu.pronto === marca(); return `<button class="sim" data-a="pronto" aria-pressed="${ok}">${ok ? 'Pronto! Toque para mexer mais' : 'Estou pronto'}</button>${espera()}`;
  }
  const rede = '<p id="rede" class="recado" hidden>Sem conexão. Tentando de novo...</p>';
  const comRede = f => () => rede + f();

  const inicioSolo = TELAS.inicio;
  TELAS.inicio = () => `${salvo() ? cartaoSolo(salvo()) : ''}${salasParadas().map(cartaoSala).join('')}<section class="jan"><div class="tit clube"><span>Jogar com amigos</span></div><div class="corpo">${erro ? `<p class="recado">${esc(erro)}</p>` : ''}
    <p>Crie uma sala e mande o link, ou entre com o código de um amigo. Todos jogam ao mesmo tempo, cada um no seu aparelho.</p>
    <label for="nomeSala">Seu nome ou o do seu time</label><input id="nomeSala" maxlength="20" autocomplete="nickname" value="${esc(nomeEntrada)}">
    <div class="duplo"><div><label for="codigo">Código da sala</label><input id="codigo" maxlength="5" autocapitalize="characters" autocomplete="off" value="${esc(convite())}"><div class="linha"><button class="sim" data-a="entrar">Entrar na sala</button></div></div>
    <div><span class="rot">Ainda não tem sala?</span><div class="linha"><button data-a="criar">Criar uma sala</button></div></div></div></div></section>
    <h2 class="sozinho">Ou jogue sozinho</h2>${inicioSolo()}`;
  const convite = () => /^#[A-Za-z0-9]{5}$/.test(location.hash) ? location.hash.slice(1).toUpperCase() : '';
  const link = () => `${location.origin}${location.pathname}#${eu.codigo}`;
  TELAS.sala = comRede(() => { const E = st.E, dono = E.dono === eu.id, t = meu.time, falta = E.cfg.adv === ADV[1] && !soAmigos(E.cfg, st.jogs.length);
    return `<div class="duas"><div>${janela(`Sala ${eu.codigo}`, `<p>Mande este link para os amigos:</p><p class="link">${esc(link())}</p><div class="linha"><button class="sim" data-a="copiar">${vez ? 'Link copiado' : 'Copiar o link'}</button></div>
      <h3>Na sala <small>${st.jogs.length} de 32</small></h3><ul class="reservas">${st.jogs.map(j => `<li>${esc(j.nome)}${j.id === E.dono ? ' (dono da sala)' : ''}${j.id === eu.id ? ', você' : ''}${st.sumidos.includes(j.id) ? ', ausente' : ''}</li>`).join('')}</ul>`)}
      ${janela('Campeonato', `${dono ? botoes(Object.keys(COMPS), E.cfg.comp, 'cfgcomp', o => COMPS[o].nome) : `<p><b>${COMPS[E.cfg.comp].nome}</b>, escolhido por ${esc(nome(E.dono))}.</p>`}${E.cfg.adv === ADV[1] && E.cfg.comp !== 'liga' ? '' : `<p class="obs">${DICAS[E.cfg.comp]}</p>`}
      <span class="rot">Quem joga</span>${dono ? botoes(ADV, E.cfg.adv || ADV[0], 'cfgadv') : `<p><b>${E.cfg.adv || ADV[0]}</b></p>`}<p class="obs">${E.cfg.adv === ADV[1] ? E.cfg.comp === 'liga' ? 'Só os times da sala. Com número ímpar de pessoas, uma folga em cada rodada.' : `Só os times da sala, com ${lista(CABEM[E.cfg.comp]).replace(' e ', ' ou ')} pessoas. ${E.cfg.comp === 'nacional' ? 'Mata-mata direto.' : E.cfg.comp === 'selecoes' ? 'Só jogadores de seleções que foram à Copa do Mundo. Grupos de 4: dois passam para o mata-mata.' : 'Grupos de 4: dois passam para o mata-mata.'}` : E.cfg.comp === 'liga' ? 'Com menos de 8 pessoas, ou com número ímpar, entram times do computador.' : 'Os times históricos completam as vagas.'}</p>
      <span class="rot">Como escolher os jogadores</span>${dono ? botoes(JEITO, E.cfg.jeito || JEITO[0], 'cfgjeito') : `<p><b>${E.cfg.jeito || JEITO[0]}</b></p>`}<p class="obs">${E.cfg.jeito === JEITO[1] ? 'Um de cada vez, numa ordem sorteada que vai e volta. Na sua vez, vale qualquer jogador de qualquer ano, e ninguém mais pode levar o mesmo jogador, nem de outro ano.' : 'Todos ao mesmo tempo. A cada vez sai um time para você levar um jogador.'}</p>
      <span class="rot">${E.cfg.jeito === JEITO[1] ? 'Times que valem' : 'Times no sorteio'}</span>${dono ? botoes(QUEM, E.cfg.quem || QUEM[0], 'cfgquem') : `<p><b>${E.cfg.quem || QUEM[0]}</b></p>`}<p class="obs">${E.cfg.jeito === JEITO[1] && E.cfg.quem !== QUEM[1] ? 'Vale qualquer time da base.' : dicaQuem(E.cfg.quem, E.cfg.comp).replace(/^Só saem/, E.cfg.jeito === JEITO[1] ? 'Só valem' : 'Só saem')}</p>
      <span class="rot">Dificuldade</span>${dono ? botoes(['Normal', 'Difícil'], E.cfg.modo, 'cfgmodo') : `<p><b>${E.cfg.modo}</b></p>`}<p class="obs">${E.cfg.modo === 'Normal' ? 'Todos veem a nota de cada jogador.' : 'As notas ficam escondidas até cada um fechar o time.'}</p>
      ${dono ? `<div class="linha"><button class="sim" data-a="comecarSala" ${falta ? 'disabled' : ''}>Começar para todos</button></div>${falta ? `<p class="obs">${E.cfg.comp === 'liga' ? 'Para jogar só entre amigos, espere mais alguém entrar.' : `${st.jogs.length === 1 ? 'Só tem você na sala' : `Vocês são ${st.jogs.length}`}. Para esta copa só entre amigos, é preciso ter ${lista(CABEM[E.cfg.comp]).replace(' e ', ' ou ')} pessoas. Com outro número, use “${ADV[0]}”.`}</p>` : ''}` : `<p>Esperando ${esc(nome(E.dono))} começar.</p>`}`)}</div>
      ${janela('Sua formação', `${botoes(Object.keys(FORM), t.forma, 'minhaForma')}<p class="obs">${FORM[t.forma].dica}. Dá para mudar durante o campeonato.</p>${campo(t.forma, [])}`)}</div>`; });
  const DICAS = { liga: 'Pontos corridos. Até 10 times, ida e volta; acima disso, só um turno.', nacional: 'Mata-mata com times históricos do Brasil completando as vagas: 16 times, ou 32 se passar de 16 pessoas.', continental: 'Formato da Libertadores: 8 grupos e depois mata-mata, com 32 times. Os históricos completam as vagas.', selecoes: 'Só jogadores de seleções que foram à Copa do Mundo, de 1950 a 2026. São 32 times: 8 grupos em turno único e mata-mata em jogo único.' };
  // Draft. A tela só é montada uma vez; depois trocam os pedaços, para o teclado não fechar enquanto a pessoa busca.
  const NOMES_POS = { GOL: 'Goleiros', ZAG: 'Zagueiros', LAT: 'Laterais', MEI: 'Meias', ATA: 'Atacantes' };
  const palavras = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
  let busca = '', filtro = '', marcado = '', indice = null;
  const indexar = () => { const b = elencos(), q = st.E.cfg.quem; if (indice?.b !== b || indice.q !== q) indice = { b, q, l: elegiveis(b, q).flatMap(k => b[k].map(x => { const c = carta(k, x); return { c, w: [...palavras(c.nome), ...palavras(c.clube), String(c.ano), String(c.ano).slice(2)] }; })) }; return indice.l; };
  // Uma linha por pessoa, com um botão para cada ano. Por posição e ordem alfabética.
  function achar() {
    const p = palavras(busca); if (!p.length && !filtro) return null; const g = new Map();
    for (const { c, w } of indexar()) if ((!filtro || c.pos === filtro) && p.every(x => w.some(y => y.startsWith(x)))) { const k = c.id + c.pos; g.get(k)?.push(c) || g.set(k, [c]); }
    const o = Object.keys(NOMES_POS); return [...g.values()].map(l => l.sort((a, b) => a.ano - b.ano)).sort((a, b) => o.indexOf(a[0].pos) - o.indexOf(b[0].pos) || a[0].nome.localeCompare(b[0].nome, 'pt') || a[0].ano - b[0].ano);
  }
  const quemE = id => id === eu.id ? 'Você' : nome(id);
  TELAS.draft = comRede(() => `<div class="duas"><section class="jan"><div class="tit"><span>Draft</span></div><div class="corpo"><div id="dVez"></div><label for="busca">Procure por nome, clube ou ano</label><input id="busca" type="search" autocomplete="off" placeholder="Ex.: Flamengo 1981"><div id="dPos"></div><div id="dLista" aria-live="off"></div></div></section><div id="dLado"></div></div>`);
  TELAS.draft.depois = () => {
    const E = st.E, k = E.picks.length, minha = vezDe(E) === eu.id, t = meu.time, ja = levados(E), seg = [1, 2, 3].filter(i => k + i < E.ordem.length * GRUPO).map(i => quemE(vezDe(E, k + i)));
    const por = (id, h) => { const e = document.getElementById(id); if (e.feito !== h) e.innerHTML = e.feito = h; }, campoBusca = document.getElementById('busca');
    if (campoBusca.value !== busca) campoBusca.value = busca;
    por('dVez', `<div class="vez ${minha ? '' : 'outro'}">${minha ? 'Sua vez de escolher' : `Vez de ${esc(nome(vezDe(E)))}`}: <b id="conta"></b> segundos<small>${seg.length ? `Depois: ${esc(seg.join(', '))}` : 'É a última escolha'}</small></div>${aviso ? `<p class="recado">${esc(aviso)}</p>` : ''}`);
    por('dPos', `<div class="linha">${Object.keys(NOMES_POS).map(p => `<button data-a="filtro" data-v="${p}" aria-pressed="${p === filtro}">${NOMES_POS[p]} (${vagas(t, p)})</button>`).join('')}</div><p class="obs">Entre parênteses, as vagas no seu time. ${noBanco(t) ? `Quem passar disso vai para o banco (${noBanco(t)} livres).` : 'O banco está completo.'}</p>`);
    const l = achar(), max = 30;
    por('dLista', !l ? '<p>Escreva um nome, um clube ou um ano, ou toque numa posição.</p>' : !l.length ? '<p>Não achei ninguém. Confira a grafia ou tente só uma parte do nome.</p>' : `<ul class="achados">${l.slice(0, max).map(cs => { const c = cs[0], q = ja.get(String(c.id)), pode = cabe(t, c, new Set());
      return `<li><span class="pos ${c.pos}">${c.pos}</span><b>${esc(c.nome)}</b>${q ? ` <small>já é de ${q === eu.id ? 'você' : esc(nome(q))}</small>` : pode ? '' : ' <small>sem vaga</small>'}${q ? '' : `<div class="linha">${cs.map(c => `<button data-a="levar" data-v="${esc(c.chave)}" aria-pressed="${marcado === c.chave}" ${pode ? '' : 'disabled'}>${marcado === c.chave ? minha ? 'Toque de novo para levar: ' : 'Marcado: ' : ''}${esc(c.clube)} ${c.ano}${E.cfg.modo === 'Difícil' ? '' : ` · ${c.nota}`}</button>`).join('')}</div>`}</li>`; }).join('')}</ul>${l.length > max ? `<p class="obs">Mostrando ${max} de ${l.length} jogadores. Escreva mais para achar os outros.</p>` : ''}`);
    por('dLado', janela('Ordem sorteada', `<ol class="reservas">${E.ordem.map((id, i) => `<li>${i + 1}. ${esc(nome(id))}${id === eu.id ? ', você' : ''}${st.sumidos.includes(id) ? ', ausente' : ''}</li>`).join('')}</ol><p class="obs">Na volta seguinte a ordem se inverte. Se o tempo acabar, o computador escolhe um dos melhores para a vaga.</p>${botaoPausa}`)
      + janela('Escolhas', k ? `<ul class="lances">${E.picks.map((x, i) => { const c = acharCarta(x, elencos()); return `<li>${i + 1}. <b>${esc(quemE(vezDe(E, i)))}</b>: ${esc(c.nome)} (${esc(c.clube)} ${c.ano})</li>`; }).reverse().join('')}</ul>` : '<p>Ninguém escolheu ainda.</p>')
      + janela(esc(t.nome), campo(t.forma, t.elenco) + (t.banco.length ? `<h3>Banco</h3><ul class="reservas">${t.banco.map(c => `<li><span class="pos ${c.pos}">${c.pos}</span>${esc(c.nome)}</li>`).join('')}</ul>` : ''), `${t.elenco.length + t.banco.length} de ${GRUPO}, ${t.forma}`)); contar();
  };
  TELAS.escolha = comRede(TELAS.escolha); TELAS.rodada = comRede(TELAS.rodada); TELAS.jogo = comRede(TELAS.jogo); TELAS.fim = comRede(TELAS.fim);
  TELAS.espera = comRede(() => { const E = st.E, l = st.jogs.map(j => [j, j.dados?.n === E.n ? j.dados.k.length : 0]), pode = E.dono === eu.id || agora() - E.desde > 300000;
    return `<div class="duas">${janela('Seu time está pronto', `<p>O campeonato começa quando todos terminarem de escolher.</p><table><thead><tr><th></th><th>Quem</th><th>Escolhidos</th></tr></thead><tbody>${l.map(([j, n], i) => `<tr class="${j.id === eu.id ? 'eu' : ''}"><td>${i + 1}</td><td>${esc(j.nome)}${st.sumidos.includes(j.id) ? ' (ausente)' : ''}</td><td>${n} de ${GRUPO}</td></tr>`).join('')}</tbody></table>
      ${pode ? '<div class="linha"><button data-a="completar">Começar sem esperar</button></div><p class="obs">O computador completa o time de quem não terminou.</p>' : ''}`)}${janela(esc(meu.time.nome), campo(meu.time.forma, meu.time.elenco))}</div>`; });
  TELAS.plateia = comRede(() => { const J = T.J; if (J.comp === 'liga') return `<div class="duas"><div>${janela('Sua folga', `<h2>Você folga nesta rodada</h2><p>Fique para ver os amigos jogarem.</p>${espera()}`)}</div>${janela(COMPS.liga.nome, T.classif(J.times))}</div>`; return `<div class="duas"><div>${janela('Você está fora', `<h2>Você caiu ${J.caiu}</h2><p>${esc(st.E.S.quedas[J.eu]?.[1] || '')}</p><p>Fique para ver os amigos jogarem.</p>${espera()}`)}</div>${janela(COMPS[J.comp].nome, `<h3>${J.mata.nome}</h3><ul class="chave">${J.mata.pares.map(([a, b], i) => `<li><span>${esc(J.times[a].nome)}</span><b>${J.mata.ida ? J.mata.ida[i].join(' x ') : 'x'}</b><span>${esc(J.times[b].nome)}</span></li>`).join('')}</ul>`)}</div>`; });

  TELAS.pausada = comRede(() => { const E = st.E, J = T.J;
    return `<div class="duas"><div>${janela('Campeonato pausado', `<h2>${E.pausada.quem === eu.id ? 'Você pausou' : `${esc(nome(E.pausada.quem))} pausou`} o campeonato</h2><p>Está tudo guardado por 30 dias. Podem fechar a página e voltar outro dia, neste mesmo aparelho, pelo link da sala ou pela tela inicial.</p><p class="link">${esc(link())}</p>
      <h3>Quem está aqui <small>${st.jogs.length - st.sumidos.length} de ${st.jogs.length}</small></h3><ul class="reservas">${st.jogs.map(j => `<li>${esc(j.nome)}${j.id === eu.id ? ', você' : ''}${st.sumidos.includes(j.id) ? ' (ausente)' : ''}</li>`).join('')}</ul>
      <div class="linha"><button class="sim" data-a="continuarSala">Continuar para todos</button></div><p class="obs">Espere a turma chegar: sem a pessoa, ${E.fase === 'draft' ? 'o computador escolhe por ela' : 'o time dela joga como está'}.</p>`)}</div>
      ${E.S && J.comp === 'liga' ? janela(COMPS.liga.nome, T.classif(J.times)) : janela(esc(meu.time.nome), campo(meu.time.forma, meu.time.elenco))}</div>`; });

  // Sair no meio guarda o seu lugar na sala; antes de começar, ou no fim, não precisa.
  function sair() { if (st?.E) { esquecer(eu.codigo); if (!['sala', 'fim'].includes(st.E.fase)) guardarParadas([{ ...eu, comp: st.E.cfg.comp, turma: st.jogs.filter(j => j.id !== eu.id).map(j => j.nome) }, ...salasParadas()]); } fechar(); }
  function fechar() { eu = st = meu = null; guardar(); desenho = ''; history.replaceState(null, '', location.pathname); T.J = solo(); T.novo.textContent = 'Novo jogo'; T.mostrar(true); }
  const salvo = () => { try { const j = JSON.parse(localStorage.getItem('terrao-v1')); return j?.fase && j.fase !== 'inicio' && j.fase !== 'fim' ? j : null; } catch { return null; } };
  const solo = () => ({ fase:'inicio', comp:'liga', quem:'Todos', modo:'Normal', nome:'', forma:'4-3-3', estilo:'Posse', temp:true }); // temp: não apaga o jogo sozinho salvo
  async function conectar(f) {
    erro = ''; const n = document.getElementById('nomeSala').value.trim(); nomeEntrada = n;
    if (!n) { erro = 'Escreva seu nome primeiro.'; return T.mostrar(); }
    try { const r = await f(n); if (r.erro) { erro = ERROS[r.erro]; return T.mostrar(); } entrarNa(r); } catch { erro = 'Não consegui conectar. Tente de novo.'; T.mostrar(); }
  }
  function entrarNa(r) { eu = r; st = meu = null; desenho = aviso = busca = filtro = marcado = ''; guardar(); history.replaceState(null, '', '#' + eu.codigo); puxar(); }
  const config = c => mandar('sala', E => ({ ...E, cfg: { ...E.cfg, ...c } }));
  const comecarSolo = ACOES.comecar; let apagar;
  const onde = j => j.fase === 'escolha' ? `escolhendo o time, ${j.times[0].elenco.length + j.times[0].banco.length} de ${GRUPO}` : j.comp === 'liga' ? `rodada ${j.rodada + 1} de ${j.cal.length}` : j.mata ? j.mata.nome.toLowerCase() : `fase de grupos, rodada ${j.rodada + 1}`;
  const cartaoSolo = j => janela('Jogo pausado', `<p><b>${esc(j.times[0].nome)}</b>, ${COMPS[j.comp || 'liga'].nome}: ${onde(j)}${j.comp === 'liga' && j.times[0].J ? `, em ${tabela(j.times).indexOf(j.times[0]) + 1}º lugar` : ''}.</p><div class="linha"><button class="sim" data-a="continuar">Continuar</button></div>`);
  const cartaoSala = s => janela(`Sala ${esc(s.codigo)}`, `<p>${COMPS[s.comp]?.nome || 'Você já estava nesta sala'}${s.turma.length ? ` com ${esc(lista(s.turma))}` : ''}.</p><div class="linha"><button class="sim" data-a="voltarSala" data-v="${esc(s.codigo)}">Voltar para a sala</button></div>`);
  Object.assign(ACOES, { sair, continuar: () => { clearTimeout(apagar); apagar = null; T.J = T.velho(salvo()); T.mostrar(true); },
    // sozinho: guarda onde parou e vai para o início
    pausar: () => { T.mostrar(); const { comp, quem, modo, times: [t] } = T.J; T.J = { ...solo(), comp, quem: quem || QUEM[0], modo: modo || 'Normal', nome: t.nome, forma: t.forma }; T.mostrar(true); },
    comecar: () => { const b = document.querySelector('[data-a=comecar]'); if (salvo() && !apagar) { b.textContent = 'Apagar o jogo pausado? Toque de novo'; apagar = setTimeout(() => { apagar = null; b.textContent = 'Começar a escolha'; }, 4000); return; } clearTimeout(apagar); apagar = null; comecarSolo(); },
    voltarSala: v => { const s = salasParadas().find(s => s.codigo === v); erro = ''; entrarNa({ codigo: s.codigo, id: s.id, segredo: s.segredo }); },
    pausarSala: () => mandar(st.E.fase, E => pausarSala(E, eu.id)), continuarSala: () => mandar(st.E.fase, E => continuarSala(E, agora())),
    criar: () => conectar(n => rpc('criar', { p_nome: n, p_estado: novaSala('liga', 'Normal') })),
    entrar: () => conectar(n => rpc('entrar', { p_nome: n, p_codigo: document.getElementById('codigo').value })),
    copiar: () => { navigator.clipboard?.writeText(link()).then(() => { vez = 1; ver(); setTimeout(() => { vez = 0; if (eu) ver(); }, 2500); }).catch(() => {}); },
    cfgcomp: v => config({ comp: v }), cfgquem: v => config({ quem: v }), cfgmodo: v => config({ modo: v }), cfgjeito: v => config({ jeito: v }), cfgadv: v => config({ adv: v }),
    filtro: v => { filtro = filtro === v ? '' : v; ver(); },
    levar: v => { const k = st.E.picks.length; if (marcado !== v || vezDe(st.E) !== eu.id) { marcado = marcado === v ? '' : v; return ver(); }
      marcado = aviso = ''; mandar('draft', E => E.picks.length === k ? escolherDraft(E, jogs(), eu.id, v, agora(), elencos(), fora) : null).then(() => { if (st?.E.fase === 'draft' && !st.E.picks.includes(v)) { aviso = 'A escolha não valeu. Tente de novo.'; ver(); } }); },
    minhaForma: v => { meu.time.forma = v; enviar(); ver(); },
    comecarSala: () => mandar('sala', E => E.cfg.jeito === JEITO[1] ? comecarDraft(E, st.jogs, agora()) : comecarEscolha(E, agora())), completar: () => mandar('escolha', E => montarCampeonato(E, jogs(), agora(), elencos(), fora)), outra: () => mandar('fim', outraVez),
    pronto: () => { meu.pronto = meu.pronto === marca() ? null : marca(); enviar(); ver(); },
  });
  // Ações que já existem: sozinho, continuam iguais; na sala, mexem no seu time e mandam para o banco.
  for (const a of ['estilo', 'mudar', 'troca']) { const f = ACOES[a]; ACOES[a] = v => { f(v); if (eu && !mexendo()) enviar(); }; }
  const parar = ACOES.parar, voltar = ACOES.voltar;
  ACOES.parar = () => { if (!eu) return parar(); const tempo = st.E.jogo.tempo; mandar('jogo', E => pararJogo(E, eu.id, tempo, agora())); };
  ACOES.voltar = () => eu ? voltarSala() : voltar();
  const trocar = ACOES.trocar, pegar = ACOES.pegar;
  ACOES.trocar = v => { if (!eu) return trocar(v); if (!meu.trocas) return; meu.trocas--; sortear(meu.sorteio.chave); enviar(); desenho = ''; ver(); };
  ACOES.pegar = v => { if (!eu) return pegar(v); const visto = meu.sorteio; naFila(async () => { if (!eu || meu.sorteio !== visto) return;
    const c = visto.cartas[v], antes = { ...meu, time: { ...meu.time, elenco: [...meu.time.elenco], banco: [...meu.time.banco] } }; contratar(meu.time, c); if (!completo(dados(), st.E.n)) sortear(); else meu.sorteio = null; aviso = ''; ver();
    try { const r = await rpc('gravar', { ...quem(), p_dados: dados(), p_chave: c.chave }); if (r.erro) { meu = antes; aviso = r.erro === 'ocupado' ? `Alguém acabou de levar ${c.nome}. Escolha outro.` : ERROS[r.erro]; } } catch { meu = antes; aviso = 'A escolha não foi enviada. Tente de novo.'; semRede = true; }
    if (eu) { st.versao = -1; ver(); puxar(); } }); };

  // Relógio da partida (3 vezes por segundo) e consulta ao banco.
  setInterval(() => { if (!eu || !st?.E) return; contar();
    if (st.E.fase === 'jogo' && T.J.jogo) { if (mexendo() && agora() > st.E.jogo.pausa.ate - 2000) voltarSala(); if (!!T.J.jogo.parou && !parado(st.E.jogo, agora())) return ver();
      const m = minutoDe(st.E.jogo, agora()), b = batidaDe(st.E, agora()); if (m !== T.J.jogo.min) { T.marcar(m); contar(); } else if (b !== T.J.jogo.bat) { T.J.jogo.bat = b; T.mostrar(); contar(); } } }, 250);
  setInterval(puxar, 1500); document.addEventListener('visibilitychange', () => { if (!document.hidden) puxar(); });
  document.addEventListener('input', e => { if (e.target.id === 'nomeSala') nomeEntrada = e.target.value; if (e.target.id === 'busca') { busca = e.target.value; TELAS.draft.depois(); } });
  addEventListener('hashchange', () => { if (!eu && convite()) { T.J = solo(); T.mostrar(true); } });
  // pelo link de uma sala em que você já estava, volta direto para ela
  try { const g = JSON.parse(localStorage.getItem(GUARDA)), c = convite(), p = c && salasParadas().find(s => s.codigo === c); if (g?.codigo && (!c || c === g.codigo)) entrarNa(g); else { if (g?.codigo) { esquecer(g.codigo); guardarParadas([{ ...g, turma: [] }, ...salasParadas()]); } if (p) ACOES.voltarSala(c); } } catch {}
};
