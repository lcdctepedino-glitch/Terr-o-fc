"""Fichas da Wikipédia (pt) -> carreiras: nome, nascimento, posição e passagens (clube, início, fim, jogos, gols)."""
import sys,json,glob,re,unicodedata,collections
N=lambda s:re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFD',str(s)).encode('ascii','ignore').decode().lower()).strip()
def limpa(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S); s=re.sub(r'<ref[^>/]*/>|<ref.*?</ref>','',s,flags=re.S); return re.sub(r'\{\{0\|[^}]*\}\}|&nbsp;',' ',s)
def campos(s):
    r={}
    for m in re.finditer(r'\{\{\s*info/',s,re.I):   # um jogador que virou político tem duas fichas
        for k,v in campo1(s,m.end()).items():
            if v and not r.get(k): r[k]=v
    return r
def campo1(s,i):
    i=i; prof=1; col=0; ini=i; partes=[]
    while i<len(s) and prof:
        d=s[i:i+2]
        if d=='{{': prof+=1; i+=2; continue
        if d=='}}': prof-=1; i+=2; continue
        if d=='[[': col+=1; i+=2; continue
        if d==']]': col-=1; i+=2; continue
        if s[i]=='|' and prof==1 and col<=0: partes.append(s[ini:i]); ini=i+1
        i+=1
    partes.append(s[ini:i-2]); r={}
    for p in partes[1:]:
        if '=' in p: a,b=p.split('=',1); r[a.strip().lower()]=b.strip()
    return r
def linhas(s):
    s=re.sub(r'\{\{\s*(?:lista simples|ubl|unbulleted list|plainlist)\s*\|?','',s,flags=re.I)
    return [x.strip(' *\n') for x in re.split(r'<br\s*/?\s*>|\n\*?',s)]
def texto(s):
    s=re.sub(r'\{\{\s*futebol\s+([^|}]+)[^}]*\}\}',r'\1',s,flags=re.I); s=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s)
    return re.sub(r"\{\{[^}]*\}\}|<[^>]*>|''+|→",' ',s).strip()
def anos(s):
    a=[int(x) for x in re.findall(r'(?<!\d)(19\d\d|20\d\d)(?!\d)',s)]
    if not a: return None
    m=re.search(r'(19|20)(\d\d)\s*[-–—/]\s*(\d\d)(?!\d)',s)
    if m and len(a)==1: a.append(int(m[1]+m[3]))
    return (a[0],a[-1] if len(a)>1 else (2026 if re.search(r'[-–—]\s*(presente|atual|$)',s.strip(),re.I) else a[0]))
def jg(s):
    s=re.sub(r'\{\{[^}]*\}\}',' ',s); g=re.search(r'\(\s*-?(\d+)',s); j=re.search(r'\d+',re.sub(r'\(.*','',s).replace('.',''))
    return (int(j[0]) if j else None, int(g[1]) if g else None)
def pos(s):
    s=N(texto(s))
    c=[(m.start(),p) for p,r in dict(GOL='goleiro|guarda redes',ZAG='zagueiro|defesa central|defensor|libero|beque|quarto zagueiro',LAT='lateral|ala(?!r)',MEI='volante|meia|meio|medio|armador',ATA='atacante|centroavante|ponta|avancado|extremo|segundo').items() for m in [re.search(r'\b(?:'+r+')',s)] if m]
    return min(c)[1] if c else None
def ficha(t,s):
    f=campos(limpa(s)); g=lambda *k:next((f[x] for x in k if f.get(x)),'')
    A=linhas(g('ano','anos')); C=linhas(g('clubes','clube')); J=linhas(g('jogos(golos)','jogos(gols)','jogos'))
    v=[]
    if g('clubes','clube'):
        v=[(c,A[i] if i<len(A) else '',J[i] if i<len(J) else '') for i,c in enumerate(C)]
    for i in range(1,45):
        c=g(f'clube{i}')
        if c: v.append((c,g(f'ano{i}',f'anos{i}'),(g(f'jogos(golos){i}',f'jogos(gols){i}',f'partidasgols{i}') or g(f'jogos{i}',f'partidas{i}')+' ('+g(f'golos{i}',f'gols{i}')+')')))
    o=[[texto(c),*a,*jg(j)] for c,a,j in ((c,anos(texto(a)),j) for c,a,j in v) if a and texto(c)]
    n=re.search(r'(?:19|20)\d\d',g('datadenascimento','nascimento_data','data de nascimento','data_nascimento'))
    sel=linhas(g('selecaonacional')); ps=linhas(g('partidasselecao')); caps=0
    for i,x in enumerate(sel):
        if x and not re.search(r'[Ss]ub|Ol[ií]mp|Futsal|Praia|[Uu]-?\d\d',x) and i<len(ps): caps=max(caps,jg(ps[i])[0] or 0)
    for i in range(1,9):
        x=g(f'seleção{i}')
        if x and not re.search(r'[Ss]ub|Ol[ií]mp|Futsal|Praia|[Uu]-?\d\d',x): caps=max(caps,jg(g(f'seleção-jogos{i}'))[0] or 0)
    return dict(caps=caps,tam=len(s),nome=texto(g('nome')) or re.sub(r' \(.*','',t),compl=texto(g('nomecompleto','nome_completo','nome completo')),nasc=int(n[0]) if n else None,pos=pos(g('posição','posicao')),p=o)
if __name__=='__main__':
    R={}
    for a in sorted(glob.glob(sys.argv[1]+'/p*.json')):
        for t,s in json.load(open(a)).items(): R[t]=ficha(t,s)
    json.dump(R,open(sys.argv[2],'w'),ensure_ascii=False)
    print(len(R),'sem posição',sum(not r['pos'] for r in R.values()),'sem passagens',sum(not r['p'] for r in R.values()),'com jogos',sum(any(x[3] for x in r['p']) for r in R.values()))
    print('sem passagens:',[t for t,r in R.items() if not r['p']][:12]); print('sem pos:',[t for t,r in R.items() if not r['pos']][:12])
    for t in('Adriano Imperador','Adílio (futebolista)','Afonsinho'): print(t,R.get(t))
    print(collections.Counter(x[0] for r in R.values() for x in r['p']).most_common(50))
