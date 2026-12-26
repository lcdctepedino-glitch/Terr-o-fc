"""Wikipédia em inglês: jogadores nascidos em 1944-1976 dos clubes com buracos. Respeita Retry-After."""
import json,os,time,urllib.request,urllib.parse,urllib.error
def api(**k):
    k.update(format='json',formatversion=2,maxlag=5)
    for n in range(8):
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
time.sleep(120)
C={'Goiás':'Goiás Esporte Clube','Náutico':'Clube Náutico Capibaribe','Ceará':'Ceará Sporting Club','Paysandu':'Paysandu Sport Club','Fortaleza':'Fortaleza Esporte Clube','Vitória':'Esporte Clube Vitória','Bahia':'Esporte Clube Bahia','Santa Cruz':'Santa Cruz Futebol Clube','Sport':'Sport Club do Recife','Remo':'Clube do Remo','Athletico-PR':'Club Athletico Paranaense','Criciúma':'Criciúma Esporte Clube','Portuguesa':'Associação Portuguesa de Desportos','Inter de Limeira':'Associação Atlética Internacional (Limeira)','Ponte Preta':'Associação Atlética Ponte Preta','América-RJ':'America Football Club (Rio de Janeiro)','Guarani':'Guarani FC','Coritiba':'Coritiba Foot Ball Club','Bragantino':'Clube Atlético Bragantino','Paraná':'Paraná Clube','Juventude':'Esporte Clube Juventude','Bangu':'Bangu Atlético Clube','Cruzeiro':'Cruzeiro Esporte Clube','Atlético-MG':'Clube Atlético Mineiro','América-MG':'América Futebol Clube (MG)','União São João':'União São João Esporte Clube','Palmeiras':'Sociedade Esportiva Palmeiras','Internacional':'Sport Club Internacional'}
nasc='|'.join(f'{a} births' for a in range(1944,1977)); f='wpe/membros.json'; m=json.load(open(f)) if os.path.exists(f) else {}
for c,n in C.items():
    if c in m: continue
    r=[];o={}
    while True:
        d=api(action='query',list='search',srsearch=f'incategory:"{n} players" incategory:"{nasc}"',srlimit=500,srprop='',srinfo='totalhits',**o); r+=[x['title'] for x in d['query']['search']]
        if 'continue' not in d: break
        o=d['continue']
    m[c]=r; json.dump(m,open(f,'w'),ensure_ascii=False); print(c,len(r),flush=True)
T=sorted({t for v in m.values() for t in v}); print('titulos',len(T),flush=True)
for i in range(0,len(T),50):
    g=f'wpe/p{i:05d}.json'
    if os.path.exists(g): continue
    r={};o={}
    while True:
        d=api(action='query',prop='revisions',rvprop='content',rvslots='main',rvsection=0,titles='|'.join(T[i:i+50]),**o)
        for x in d['query']['pages']:
            if x.get('revisions'): r[x['title']]=x['revisions'][0]['slots']['main']['content']
        if 'continue' not in d: break
        o=d['continue']
    json.dump(r,open(g,'w'),ensure_ascii=False); print(i,len(r),flush=True)
print('FIM')
