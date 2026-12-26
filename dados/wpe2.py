"""Wikipédia em inglês: jogadores nascidos em 1944-1976 dos clubes com buracos. Respeita Retry-After."""
import json,os,re,time,urllib.request,urllib.parse,urllib.error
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
C={}
for c,ps in {'Cruzeiro':['Cruzeiro E'],'Palmeiras':['Sociedade Esportiva P','SE Palmeiras'],'Internacional':['Sport Club Int','SC Int'],'Botafogo':['Botafogo'],'Fluminense':['Fluminense F'],'Vasco':['CR Vasco','Club de Regatas Vasco'],'Corinthians':['Sport Club Cor','SC Corinthians'],'Santos':['Santos FC'],'Grêmio':['Grêmio F']}.items():
    for p in ps:
        for x in api(action='query',list='allcategories',acprefix=p,aclimit=100)['query']['allcategories']:
            if re.search(r'(players|footballers)$',x['category']) and not re.search(r'women|\(SP\)|Futebol Clube|\(PB\)|\(DF\)',x['category']): C.setdefault(c+' '+x['category'],x['category'])
print(C,flush=True)
nasc='|'.join(f'{a} births' for a in range(1944,1977)); f='wpe/membros.json'; m=json.load(open(f)) if os.path.exists(f) else {}
for c,n in C.items():
    if c in m: continue
    r=[];o={}
    while True:
        d=api(action='query',list='search',srsearch=f'incategory:"{n}" incategory:"{nasc}"',srlimit=500,srprop='',srinfo='totalhits',**o); r+=[x['title'] for x in d['query']['search']]
        if 'continue' not in d: break
        o=d['continue']
    m[c]=r; json.dump(m,open(f,'w'),ensure_ascii=False); print(c,len(r),flush=True)
ja={t for a in __import__('glob').glob('wpe/p*.json') for t in json.load(open(a))}
T=sorted({t for v in m.values() for t in v}-ja); print('titulos',len(T),flush=True)
for i in range(0,len(T),50):
    g=f'wpe/p9{i:04d}.json'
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
