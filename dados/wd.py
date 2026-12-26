import json,sys,os,time,urllib.request,urllib.parse
ix=json.load(open(sys.argv[1])); O=sys.argv[2]; T0=time.time()
UA={'User-Agent':'football-squads-research/0.1 (generic script)','Accept':'application/sparql-results+json'}
def q(s):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql?query='+urllib.parse.quote(s),headers=UA),timeout=50))['results']['bindings']
        except Exception as e: err=e; time.sleep(65)
    print('ERRO',err); return None
P=sys.argv[3].split(',')
for c in sorted([c for c in ix['clubs'] if c[2]&1],key=lambda c:P.index(c[3]) if c[3] in P else 99):
    f=f'{O}/{c[3]}.json'
    if os.path.exists(f): continue
    if time.time()-T0>6600: print('continua'); break
    r=q('''SELECT ?p ?nome ?pt ?pos ?nasc ?i ?f ?j ?g WHERE { ?p p:P54 ?s . ?s ps:P54 wd:%s . ?p wdt:P31 wd:Q5 .
 OPTIONAL{?s pq:P580 ?i} OPTIONAL{?s pq:P582 ?f} OPTIONAL{?s pq:P1350 ?j} OPTIONAL{?s pq:P1351 ?g} OPTIONAL{?p wdt:P413 ?pos} OPTIONAL{?p wdt:P569 ?nasc}
 OPTIONAL{?a schema:about ?p; schema:isPartOf <https://pt.wikipedia.org/>; schema:name ?pt}
 OPTIONAL{?p rdfs:label ?l1 FILTER(lang(?l1)="pt")} OPTIONAL{?p rdfs:label ?l2 FILTER(lang(?l2)="en")} BIND(COALESCE(?l1,?l2) AS ?nome) }'''%c[3])
    if r is None: continue
    L=[{k:v['value'] for k,v in b.items()} for b in r]; json.dump(L,open(f,'w'),ensure_ascii=False)
    print(c[0][:30],len({x['p'] for x in L}),'ptwiki',len({x['p'] for x in L if 'pt' in x}),'datados',len({x['p'] for x in L if 'i' in x}),flush=True)
    time.sleep(62)
print(len(os.listdir(O)),'de',len(ix['clubs']))
