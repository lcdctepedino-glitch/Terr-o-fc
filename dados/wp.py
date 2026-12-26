import json,sys,os,time,urllib.request,urllib.parse,urllib.error
O=sys.argv[1]; PAUSA=[3]
def api(**k):
    k.update(format='json',formatversion=2)
    for n in range(12):
        time.sleep(PAUSA[0])
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://pt.wikipedia.org/w/api.php',data=urllib.parse.urlencode(k).encode(),headers={'User-Agent':'football-squads-research/0.1 (generic script)'}),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=int(e.headers.get('retry-after') or 30); PAUSA[0]=min(PAUSA[0]*1.5,30); print('429, espera',w,'pausa',PAUSA,flush=True); time.sleep(w+1)
    raise SystemExit('limite persistente')
def tudo(lista,**k):
    r=[];c={}
    while True:
        d=api(action='query',list=lista,**k,**c); r+=d['query'][lista]
        if 'continue' not in d: return r
        c=d['continue']
f=O+'/cats.json'
if not os.path.exists(f): json.dump([(x['category'],x['pages']) for p in('Futebolistas do ','Futebolistas da ') for x in tudo('allcategories',acprefix=p,aclimit=500,acprop='size')],open(f,'w'),ensure_ascii=False)
cats=json.load(open(f)); print('categorias',len(cats),flush=True)
if len(sys.argv)<3: print([c for c in cats if c[1]>150]); sys.exit()
al=json.load(open(sys.argv[2])); f=O+'/membros.json'; m=json.load(open(f)) if os.path.exists(f) else {}
for c in al:
    if c not in m: m[c]=[x['title'] for x in tudo('categorymembers',cmtitle='Categoria:'+c,cmlimit=500,cmnamespace=0)]; json.dump(m,open(f,'w'),ensure_ascii=False); print(c,len(m[c]),flush=True)
T=sorted({t for v in m.values() for t in v}); print('titulos',len(T),flush=True)
for i in range(0,len(T),50):
    g=f'{O}/p{i:05d}.json'
    if os.path.exists(g): continue
    r={};c={}
    while True:
        d=api(action='query',prop='revisions',rvprop='content',rvslots='main',rvsection=0,titles='|'.join(T[i:i+50]),**c)
        for x in d['query']['pages']:
            if x.get('revisions'): r[x['title']]=x['revisions'][0]['slots']['main']['content']
        if 'continue' not in d: break
        c=d['continue']
    json.dump(r,open(g,'w'),ensure_ascii=False); print(i,len(r),flush=True)
print('FIM')
