"""Lado do defensor (ZAG/LAT) pelo campo position da ficha na Wikipédia em inglês. 50 páginas por pedido, espera o Retry-After."""
import json,os,re,time,urllib.error,urllib.parse,urllib.request
O='sel/posen.json'; R=json.load(open(O)) if os.path.exists(O) else {}; L=[t for t in json.load(open('sel/amb.json')) if t not in R]; print(len(L),flush=True)
def lado(s):
    m=re.search(r'\n\s*\|\s*position\s*=([^\n]*)',s,re.I); q=(m[1] if m else '').lower(); c=min([q.find(k) for k in('centre-back','center-back','centre back','center back','central def','centre-half','centre half','sweeper','libero','stopper') if k in q] or [999]); l=min([q.find(k) for k in('full-back','full back','fullback','left-back','right-back','left back','right back','wing-back','wing back','wingback') if k in q] or [999])
    return None if c==l else 'ZAG' if c<l else 'LAT'
for i in range(0,len(L),50):
    B=L[i:i+50]; u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',redirects=1,format='json',formatversion=2,prop='revisions',rvprop='content',rvslots='main',rvsection=0,titles='|'.join(B)))
    while 1:
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'football-squads-research/0.1 (generic script)'}),timeout=50))['query']; break
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            s=int(e.headers.get('Retry-After') or 60); print('429 espera',s,flush=True); time.sleep(s+1)
    m={x['from']:x['to'] for k in('normalized','redirects') for x in d.get(k,[])}; pg={p['title']:p for p in d['pages']}
    for t in B:
        f=t
        for _ in range(3): f=m.get(f,f)
        r=(pg.get(f) or {}).get('revisions'); R[t]=lado(r[0]['slots']['main']['content']) if r else None
    json.dump(R,open(O,'w'),ensure_ascii=False); print(i,sum(1 for v in R.values() if v),flush=True); time.sleep(6)
print('FIM')
