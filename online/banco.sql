-- Salas do Terrão FC. Ninguém lê nem escreve nas tabelas direto: só pelas cinco funções abaixo.
create table public.salas (
  codigo text primary key, estado jsonb not null, passo int not null default 0, versao int not null default 1,
  mexida timestamptz not null default now());
create table public.jogadores (
  codigo text not null references public.salas on delete cascade, id uuid not null default gen_random_uuid(),
  segredo uuid not null default gen_random_uuid(), nome text not null, dados jsonb not null default '{}',
  ordem int not null, visto timestamptz not null default now(), primary key (codigo, id));
alter table public.salas enable row level security;
alter table public.jogadores enable row level security;
revoke all on public.salas, public.jogadores from public, anon, authenticated;

create function public.terrao_entrar(p_codigo text, p_nome text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare s public.salas; j public.jogadores; n int; nm text := left(btrim(p_nome), 20);
begin
  select * into s from public.salas where codigo = upper(btrim(p_codigo)) for update;
  if s.codigo is null then return jsonb_build_object('erro', 'nao_existe'); end if;
  if s.estado->>'fase' <> 'sala' then return jsonb_build_object('erro', 'comecou'); end if;
  select count(*) into n from public.jogadores where codigo = s.codigo;
  if n >= 32 then return jsonb_build_object('erro', 'cheia'); end if;
  if nm = '' then nm := 'Time ' || (n + 1); end if;
  if exists (select 1 from public.jogadores where codigo = s.codigo and lower(nome) = lower(nm)) then nm := left(nm, 17) || ' ' || (n + 1); end if;
  insert into public.jogadores (codigo, nome, ordem) values (s.codigo, nm, n) returning * into j;
  update public.salas set versao = versao + 1, mexida = now() where codigo = s.codigo;
  return jsonb_build_object('codigo', s.codigo, 'id', j.id, 'segredo', j.segredo);
end $$;

create function public.terrao_criar(p_nome text, p_estado jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare c text; r jsonb; letras text := 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
begin
  if octet_length(p_estado::text) > 2000 then raise exception 'estado grande demais'; end if;
  delete from public.salas where mexida < now() - interval '30 days';
  if (select count(*) from public.salas) >= 2000 then return jsonb_build_object('erro', 'lotado'); end if;
  loop
    select string_agg(substr(letras, 1 + floor(random() * length(letras))::int, 1), '') into c from generate_series(1, 5);
    exit when not exists (select 1 from public.salas where codigo = c);
  end loop;
  insert into public.salas (codigo, estado) values (c, p_estado || '{"fase":"sala"}');
  r := public.terrao_entrar(c, p_nome);
  update public.salas set estado = estado || jsonb_build_object('dono', r->>'id') where codigo = c;
  return r;
end $$;

-- Devolve o estado só quando mudou desde p_versao. sumidos: quem não aparece há 40 segundos.
create function public.terrao_ler(p_codigo text, p_id uuid, p_segredo uuid, p_versao int) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare s public.salas; r jsonb;
begin
  update public.jogadores set visto = now() where codigo = p_codigo and id = p_id and segredo = p_segredo;
  if not found then return jsonb_build_object('erro', 'fora'); end if;
  select * into s from public.salas where codigo = p_codigo;
  r := jsonb_build_object('agora', floor(extract(epoch from clock_timestamp()) * 1000), 'versao', s.versao, 'sumidos',
    (select coalesce(jsonb_agg(id), '[]') from public.jogadores where codigo = p_codigo and visto < now() - interval '40 seconds'));
  if s.versao is distinct from p_versao then
    r := r || jsonb_build_object('estado', s.estado, 'passo', s.passo, 'jogadores',
      (select jsonb_agg(jsonb_build_object('id', id, 'nome', nome, 'dados', dados) order by ordem) from public.jogadores where codigo = p_codigo));
  end if;
  return r;
end $$;

-- Grava o time da pessoa. Com p_chave, só grava se mais ninguém da sala tiver esse jogador.
create function public.terrao_gravar(p_codigo text, p_id uuid, p_segredo uuid, p_dados jsonb, p_chave text default null) returns jsonb
language plpgsql security definer set search_path = '' as $$
begin
  if octet_length(p_dados::text) > 8000 then raise exception 'dados grandes demais'; end if;
  if not exists (select 1 from public.jogadores where codigo = p_codigo and id = p_id and segredo = p_segredo) then return jsonb_build_object('erro', 'fora'); end if;
  perform 1 from public.salas where codigo = p_codigo for update; -- uma escolha por vez
  if p_chave is not null and exists (select 1 from public.jogadores where codigo = p_codigo and id <> p_id and dados->'n' = p_dados->'n' and dados->'k' ? p_chave)
    then return jsonb_build_object('erro', 'ocupado'); end if;
  update public.jogadores set dados = p_dados, visto = now() where codigo = p_codigo and id = p_id;
  update public.salas set versao = versao + 1, mexida = now() where codigo = p_codigo;
  return '{"ok":true}';
end $$;

-- Passa a sala adiante. Só vale para quem viu o passo atual: se dois aparelhos tentarem juntos, o segundo não faz nada.
create function public.terrao_avancar(p_codigo text, p_id uuid, p_segredo uuid, p_passo int, p_estado jsonb) returns jsonb
language plpgsql security definer set search_path = '' as $$
begin
  if octet_length(p_estado::text) > 200000 then raise exception 'estado grande demais'; end if;
  if not exists (select 1 from public.jogadores where codigo = p_codigo and id = p_id and segredo = p_segredo) then return jsonb_build_object('erro', 'fora'); end if;
  update public.salas set estado = p_estado, passo = passo + 1, versao = versao + 1, mexida = now() where codigo = p_codigo and passo = p_passo;
  return jsonb_build_object('ok', found);
end $$;

revoke execute on function public.terrao_entrar, public.terrao_criar, public.terrao_ler, public.terrao_gravar, public.terrao_avancar from public;
grant execute on function public.terrao_entrar, public.terrao_criar, public.terrao_ler, public.terrao_gravar, public.terrao_avancar to anon, authenticated;
