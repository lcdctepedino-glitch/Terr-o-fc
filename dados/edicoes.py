import json,sys,os,time,urllib.request,urllib.parse,urllib.error
# espera o coletor de fichas acabar para não somar pedidos ao mesmo site
while not os.path.exists('wp/p05650.json') and time.time()<float(sys.argv[1])+7000: time.sleep(20)
T=[f'Campeonato Brasileiro de Futebol de {a}' for a in range(1980,2003)]+['Campeonato Brasileiro de Futebol de 1987 - Módulo Verde','Copa União','Copa João Havelange','Campeonato Brasileiro de Futebol de 1979']; R={}
for i in range(0,len(T),9):
    c={}
    while True:
        k=dict(action='query',prop='revisions',rvprop='content',rvslots='main',redirects=1,titles='|'.join(T[i:i+9]),format='json',formatversion=2,**c)
        try: d=json.load(urllib.request.urlopen(urllib.request.Request('https://pt.wikipedia.org/w/api.php',data=urllib.parse.urlencode(k).encode(),headers={'User-Agent':'football-squads-research/0.1 (generic script)'}),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(int(e.headers.get('retry-after') or 30)+20); continue
        for x in d['query']['pages']:
            if x.get('revisions'): R[x['title']]=x['revisions'][0]['slots']['main']['content']
        time.sleep(30)
        if 'continue' not in d: break
        c=d['continue']
json.dump(R,open('out/edicoes.json','w'),ensure_ascii=False); print({k:len(v) for k,v in R.items()})
