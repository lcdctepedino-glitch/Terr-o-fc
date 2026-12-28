"""Títulos que o Wikidata não achou: resolve redirecionamentos na Wikipédia em inglês e guarda em sel/redir.json."""
import json,urllib.error,urllib.request,urllib.parse,time
w=json.load(open('sel/wd.json')); L=sorted({t for f in('sel/titulos.json','sel/titulos26.json') for t in json.load(open(f)) if w.get(t) is None}); R={}
print(len(L),L[:60])
for i in range(0,len(L),50):
    u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',redirects=1,format='json',formatversion=2,prop='pageprops|langlinks',ppprop='wikibase_item',lllang='pt',lllimit='max',titles='|'.join(L[i:i+50])))
    while 1:
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'football-squads-research/0.1 (generic script)'}),timeout=50))['query']; break
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            s=int(e.headers.get('Retry-After') or 60); print('429 espera',s,flush=True); time.sleep(s+1)
    m={x['from']:x['to'] for k in('normalized','redirects') for x in d.get(k,[])}; pg={p['title']:p for p in d['pages']}
    for t in L[i:i+50]:
        f=t
        for _ in range(3): f=m.get(f,f)
        p=pg.get(f,{}); R[t]=dict(alvo=f,q=p.get('pageprops',{}).get('wikibase_item'),pt=(p.get('langlinks') or [{}])[0].get('title'))
    time.sleep(5)
json.dump(R,open('sel/redir.json','w'),ensure_ascii=False)
print(sum(1 for r in R.values() if r['q']),[t for t,r in R.items() if not r['q']][:60])
json.dump(sorted({r['alvo'] for r in R.values() if r['q'] and r['alvo'] not in w}),open('sel/titulos_redir.json','w'),ensure_ascii=False)
