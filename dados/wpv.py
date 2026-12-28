"""Wikipédia em inglês: convocados das Copas e jogadores nascidos em 1912-1962 dos clubes (para 1950-1979). Respeita Retry-After."""
import json,os,re,time,glob,urllib.request,urllib.parse,urllib.error
def api(**k):
    k.update(format='json',formatversion=2,maxlag=5)
    for n in range(12):
        time.sleep(6)
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php',data=urllib.parse.urlencode(k).encode(),headers={'User-Agent':'football-squads-research/0.1 (generic script)'}),timeout=60))
            if 'error' not in d: return d
            w=30; print(d['error'].get('info','')[:120],flush=True)
        except urllib.error.HTTPError as e:
            if e.code not in(429,503): raise
            ra=e.headers.get('retry-after') or ''; w=max(60*(n+1),int(ra) if ra.isdigit() else 0); print(e.code,'espera',w,flush=True)
        time.sleep(w)
    raise SystemExit('limite persistente; parando')
def paginas(T,**x):
    r={};o={}
    while True:
        d=api(action='query',prop='revisions',rvprop='content',rvslots='main',redirects=1,titles='|'.join(T),**x,**o)
        for p in d['query']['pages']:
            if p.get('revisions'): r[p['title']]=p['revisions'][0]['slots']['main']['content']
        if 'continue' not in d: return r
        o=d['continue']
A=[1950,1954,1958,1962,1966,1970,1974,1978,1982,1986,1990,1994,1998,2002,2006,2010,2014,2018,2022,2026]
for i in range(19,-1,-2):   # as mais novas primeiro
    g=f'sel/sq{i}.json'
    if not os.path.exists(g): r=paginas([f'{a} FIFA World Cup squads' for a in A[max(i-1,0):i+1]]); json.dump(r,open(g,'w'),ensure_ascii=False); print({k:len(v) for k,v in r.items()},flush=True)
C={}
for c,ps in {'Grêmio':['Grêmio F'],'Internacional':['SC Int'],'Cruzeiro':['Cruzeiro E'],'Atlético-MG':['Clube Atlético M'],'Corinthians':['SC Corinthians P'],'Bangu':['Bangu'],'América-RJ':['America Football Club (R'],'Portuguesa':['Associação Portuguesa de D'],'Bahia':['EC Bahia','Esporte Clube Bahia'],'Botafogo':['Botafogo FR'],'Vasco':['CR Vasco'],'Flamengo':['CR Flamengo'],'Fluminense':['Fluminense FC'],'São Paulo':['São Paulo FC'],'Palmeiras':['SE Palmeiras'],'Santos':['Santos FC'],'Coritiba':['Coritiba'],'Athletico-PR':['Club Athletico P'],'Guarani':['Guarani FC'],'Ponte Preta':['Associação Atlética Ponte'],'Santa Cruz':['Santa Cruz F'],'Sport':['Sport Club do R'],'Náutico':['Clube Náutico Cap'],'América-MG':['América Futebol Clube (M'],'Vitória':['Esporte Clube Vit'],'Ceará':['Ceará S'],'Fortaleza':['Fortaleza E'],'Paysandu':['Paysandu'],'Remo':['Clube do Remo']}.items():
    for p in ps:
        for x in api(action='query',list='allcategories',acprefix=p,aclimit=50)['query']['allcategories']:
            if re.search(r'(players|footballers)$',x['category']) and not re.search(r'women|\(SP\)|basket|\(PB\)|\(DF\)|Burkina|Guyana|Ouaga|futsal|beach',x['category']): C[c+' '+x['category']]=x['category']
print(C,flush=True); nasc='|'.join(f'{a} births' for a in range(1912,1963)); f='wpv/membros.json'; m=json.load(open(f)) if os.path.exists(f) else {}
for c,n in C.items():
    if c in m: continue
    r=[];o={}
    while True:
        d=api(action='query',list='search',srsearch=f'incategory:"{n}" incategory:"{nasc}"',srlimit=500,srprop='',srinfo='totalhits',**o); r+=[x['title'] for x in d['query']['search']]
        if 'continue' not in d: break
        o=d['continue']
    m[c]=r; json.dump(m,open(f,'w'),ensure_ascii=False); print(c,len(r),flush=True)
ja={t for a in glob.glob('wpe/p*.json') for t in json.load(open(a))}
T=sorted({t for v in m.values() for t in v}-ja); print('titulos',len(T),flush=True)
for i in range(0,len(T),50):
    g=f'wpv/p{i:05d}.json'
    if not os.path.exists(g): r=paginas(T[i:i+50],rvsection=0); json.dump(r,open(g,'w'),ensure_ascii=False); print(i,len(r),flush=True)
print('FIM')
