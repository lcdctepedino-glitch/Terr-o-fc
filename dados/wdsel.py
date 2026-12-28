"""Wikidata: para cada convocado (título na Wikipédia em inglês), nº de Wikipédias, posições e título em português. Um pedido por minuto."""
import json,sys,os,time,csv,urllib.request,urllib.parse
def q(s):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':s}).encode(),headers={'User-Agent':'football-squads-research/0.1 (generic script)','Accept':'application/sparql-results+json'}),timeout=58))['results']['bindings']
        except Exception as e: print('ERRO',str(e)[:100],flush=True); time.sleep(70)
T=sorted(json.load(open(sys.argv[1]))); O=sys.argv[2]; R=json.load(open(O)) if os.path.exists(O) else {}
T=[t for t in T if t not in R]; print(len(T),flush=True); N=300
for i in range(0,len(T),N):
    L=T[i:i+N]; r=q('''SELECT ?t ?p ?sl ?pt (GROUP_CONCAT(DISTINCT ?pos;separator=" ") AS ?ps) WHERE { VALUES ?t {%s} ?a schema:name ?t; schema:isPartOf <https://en.wikipedia.org/>; schema:about ?p. ?p wikibase:sitelinks ?sl. OPTIONAL{?p wdt:P413 ?pos} OPTIONAL{?b schema:about ?p; schema:isPartOf <https://pt.wikipedia.org/>; schema:name ?pt} } GROUP BY ?t ?p ?sl ?pt'''%' '.join(json.dumps(t,ensure_ascii=False)+'@en' for t in L))
    if r is None: continue
    for b in r: R[b['t']['value']]=dict(p=b['p']['value'].split('/')[-1],sl=int(b['sl']['value']),pt=b.get('pt',{}).get('value'),pos=[x.split('/')[-1] for x in b.get('ps',{}).get('value','').split()])
    for t in L: R.setdefault(t,None)
    json.dump(R,open(O,'w'),ensure_ascii=False); print(i,len(r),flush=True); time.sleep(61)
print('FIM')
