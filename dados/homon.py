"""Convocados cuja página caiu em desambiguação: acha no Wikidata pela data de nascimento + nome. Um pedido."""
import json,csv,urllib.request,urllib.parse,unicodedata,re,collections
w=json.load(open('sel/wd.json')); r=json.load(open('sel/redir.json')); N=lambda s:set(re.sub(r'[^a-z ]','',unicodedata.normalize('NFD',s.lower().replace('-',' '))).split())
R=[t for t,x in r.items() if w.get(x['alvo']) and not w[x['alvo']]['pos']]; D={}
for x in csv.DictReader(open('wc/players.csv')):
    t=urllib.parse.unquote(x['player_wikipedia_link'].split('/wiki/')[-1]).replace('_',' ')
    if t in R: D[t]=x['birth_date']
print(len(R),len(D),set(R)-set(D))
q='''SELECT ?p ?d ?sl ?pt ?l (GROUP_CONCAT(DISTINCT ?pos;separator=" ") AS ?ps) WHERE { VALUES ?d {%s} ?p wdt:P569 ?d; wdt:P106 wd:Q937857; wikibase:sitelinks ?sl; rdfs:label ?l. FILTER(LANG(?l)="en") OPTIONAL{?p wdt:P413 ?pos} OPTIONAL{?b schema:about ?p; schema:isPartOf <https://pt.wikipedia.org/>; schema:name ?pt} } GROUP BY ?p ?d ?sl ?pt ?l'''%' '.join(f'"{d}T00:00:00Z"^^xsd:dateTime' for d in set(D.values()) if len(d)==10)
B=json.load(urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql',data=urllib.parse.urlencode({'query':q}).encode(),headers={'User-Agent':'football-squads-research/0.1 (generic script)','Accept':'application/sparql-results+json'}),timeout=58))['results']['bindings']
for t in R:
    n=N(re.sub(r'\(.*','',t)); c=[b for b in B if D.get(t)==b['d']['value'][:10] and n&N(b['l']['value'])]; c.sort(key=lambda b:(-len(n&N(b['l']['value'])),-int(b['sl']['value'])))
    w[t]=None
    if c: b=c[0]; w[t]=dict(p=b['p']['value'].split('/')[-1],sl=int(b['sl']['value']),pt=b.get('pt',{}).get('value'),pos=[x.split('/')[-1] for x in b.get('ps',{}).get('value','').split()]); print(t,'->',b['l']['value'],w[t]['sl'])
    else: print('SEM',t)
    w[r[t]['alvo']]=None
json.dump(w,open('sel/wd.json','w'),ensure_ascii=False)
