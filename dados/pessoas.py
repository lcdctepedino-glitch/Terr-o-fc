"""A mesma pessoa com um só código em todos os anos. Provas: mesma página da Wikipédia/Wikidata; mesmo nascimento com nome completo igual; mesmo nome, no mesmo clube, em anos vizinhos, sem nascimento diferente. O resto (MAO) foi conferido no olho."""
import json,collections,re,sys,unicodedata,pandas as pd
B=json.load(open(sys.argv[1])); N=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',re.sub(r'\s*\(.*','',str(s)).lower())).strip()
MAO=json.load(open('idm/mao.json'))  # [[código, código], ...]
I=collections.defaultdict(lambda:dict(n=collections.Counter(),cy=set(),pos=collections.Counter(),nota=0,t=set(),nasc=set(),nomes=set())); sq=collections.defaultdict(set)
for k,l in B.items():
    c,y=k.split('|')
    for x in l: q=I[x[0]]; q['n'][N(x[1])]+=1; q['cy'].add((c,int(y))); q['pos'][x[2]]+=1; q['nota']=max(q['nota'],x[3]); q['nome']=x[1]; sq[k].add(x[0])
m20={int(k):v for k,v in json.load(open('idm/20.json')).items()}; m25={int(k):v for k,v in json.load(open('idm/25.json')).items()}; t20={v[0]:v for v in m20.values()}
def poe(i,v):
    if i in I: I[i]['t'].add(v[0]); I[i]['nasc']|={v[1]} if v[1] else set(); I[i]['nomes'].add(N(v[2] or v[0]))
for m in(m20,m25):
    for i,v in m.items(): poe(i,v)
for t,i in json.load(open('idm/20ids.json')).items(): poe(i,t20[t])
pr=pd.read_csv('data/football-datasets/datalake/transfermarkt/player_profiles/player_profiles.csv',usecols=['player_id','player_name','name_in_home_country','date_of_birth'],low_memory=False).drop_duplicates('player_id').set_index('player_id'); tm={int(k):v for k,v in json.load(open('idm/tm.json')).items()}
inv=collections.defaultdict(set); [inv[v].add(k) for k,v in tm.items()]
for i in list(I):
    for p in inv.get(i,set())|({i-10**7} if 10**7<=i<2*10**7 else set()):
        if p in pr.index:
            r=pr.loc[p]; b=str(r.date_of_birth)[:4]; I[i]['t'].add(f'tm{p}')
            if b.isdigit(): I[i]['nasc'].add(int(b))
            if isinstance(r.name_in_home_country,str): I[i]['nomes'].add(N(r.name_in_home_country))
pai={i:i for i in I}; grupo={i:{i} for i in I}; M=[]; CONFL=[]
junto={(a,b) for s in sq.values() for a in s for b in s if a<b}
P={'GOL':0,'ZAG':1,'LAT':1.6,'MEI':2.4,'ATA':3.2}; pos=lambda i:I[i]['pos'].most_common(1)[0][0]
def raiz(i):
    while pai[i]!=i: i=pai[i]
    return i
def choque(a,b):
    A={y:c for c,y in I[a]['cy']}; Z={y:c for c,y in I[b]['cy']}; return sum(A[y]!=Z[y] for y in A.keys()&Z.keys())
def gap(a,b,clube): return min([abs(y-w) for c,y in I[a]['cy'] for e,w in I[b]['cy'] if c==e or not clube] or [99])
def une(a,b,por):
    if (pos(a)=='GOL')!=(pos(b)=='GOL') and por!='M': return
    if por=='nome' and (abs(P[pos(a)]-P[pos(b)])>.9 or choque(a,b)>1): return
    a,b=raiz(a),raiz(b)
    if a==b: return
    na={z for x in grupo[a] for z in I[x]['nasc']}; nb={z for x in grupo[b] for z in I[x]['nasc']}
    if por=='nome' and na and nb and min(abs(x-y) for x in na for y in nb)>1: return
    if any((min(x,y),max(x,y)) in junto for x in grupo[a] for y in grupo[b]): CONFL.append((por,I[a]['nome'],I[b]['nome'],a,b)); return
    if b<a: a,b=b,a
    pai[b]=a; grupo[a]|=grupo.pop(b); M.append((por,a,b))
por=collections.defaultdict(list)
for i,q in I.items():
    for t in q['t']: por['pagina',t].append(i)
    for n in q['nomes']:
        if len(n.split())>=3:
            for y in q['nasc']: por['nascimento',n,y].append(i)
for k,l in por.items():
    for b in l[1:]: une(l[0],b,k[0])
for a,b in MAO: une(a,b,'M')
nomes=collections.defaultdict(list)
for i,q in I.items(): nomes[q['n'].most_common(1)[0][0]].append(i)
for n,l in nomes.items():
    for a in l:
        for b in l:
            if a<b and gap(a,b,True)<=2: une(a,b,'nome')
d=lambda i:f"{I[i]['nome']} {min(y for _,y in I[i]['cy'])}-{max(y for _,y in I[i]['cy'])} {'/'.join(sorted({c for c,_ in I[i]['cy']})[:4])} {pos(i)}{I[i]['nota']} n{sorted(I[i]['nasc'])}"
print(len(I),'códigos',len(grupo),'pessoas',collections.Counter(m[0] for m in M),'com nascimento',sum(bool(q['nasc']) for q in I.values()),'| de nota 80+ sem nascimento',sum(q['nota']>=80 and not q['nasc'] for q in I.values())); print('CONFL',CONFL)
if len(sys.argv)>2:
    o={}; 
    for k,l in B.items(): o[k]=[[raiz(x[0])]+x[1:] for x in l]; assert len({x[0] for x in o[k]})==len(l),k
    json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
else:
    print('POR NOME'); [print(' ',d(a),'=',d(b)) for q,a,b in M if q=='nome' and max(I[a]['nota'],I[b]['nota'])>=78]
    L=[i for i in I if raiz(i)==i]; V=[]
    for a in L:
        x=set(I[a]['n'].most_common(1)[0][0].split())
        for b in L:
            if a==b or max(I[a]['nota'],I[b]['nota'])<82 or (pos(a)=='GOL')!=(pos(b)=='GOL') or abs(P[pos(a)]-P[pos(b)])>.9: continue
            y=set(I[b]['n'].most_common(1)[0][0].split())
            if not(x<y or x==y and a<b) or gap(a,b,False)>3 or choque(a,b)>1 or (min(a,b),max(a,b)) in junto: continue
            na,nb=I[a]['nasc'],I[b]['nasc']
            if na and nb and min(abs(p-q) for p in na for q in nb)>1: continue
            V.append((-max(I[a]['nota'],I[b]['nota']),d(a)+' ? '+d(b)+f' [{a},{b}]'))
    print(len(V),'A CONFERIR'); [print(' ',v[1]) for v in sorted(V)]
