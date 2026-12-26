"""Monta 1980-2002 e completa buracos de 2003-2013. Entrada: elencos_todos.json. Saída: elencos_1980.json"""
import sys,os,json,re,glob,collections,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fichas import N,limpa; from partic2 import clubes,D; from notas80 import tabela,formula
def classif(a):
    r=[]
    for k in D:
        if str(a) not in k and not(a==2000 and 'João Hav' in k): continue
        s=limpa(D[k]); h=[(m.start(),m[2]) for m in re.finditer(r'^(=+)\s*(.*?)\s*=+\s*$',s,re.M)]+[(len(s),'')]
        alvo=[clubes(s[p:h[i+1][0]]) for i,(p,t) in enumerate(h[:-1]) if (re.search('Módulo Azul',t) if a==2000 else re.search('classificação (final|geral)',t,re.I))]
        if a==1980 or a==1983 or a==1984: alvo.append(next(clubes(s[p:h[i+1][0]]) for i,(p,t) in enumerate(h[:-1]) if t=='Participantes'))
        for l in alvo:
            for c in l:
                if c not in r and not(c=='Paraná' and a<1993): r.append(c)
    return r
base=json.load(open('out/elencos_todos.json')); PT={a:classif(a) for a in range(1980,2003)}
print({a:len(v) for a,v in PT.items()})
d,P,E=tabela(); d=d[d.y<=2013]; v=formula(d)
def curto(r):
    n=re.sub(r'\s*\(.*','',r.nome).strip()
    n=re.sub(r'\s+',' ',re.sub(r'[^\x00-\u024f]+','',n)).strip()
    n={'Bruno Fernandes de Souza':'Bruno','João Leite da Silva Neto':'João Leite','Marco Aurélio Mehmet Aurélio':'Marco Aurélio'}.get(n,n)
    if P[r.t]['fonte']=='wd':
        w=n.split()
        if len(w)>2: n=' '.join(w[:3] if w[1].lower() in('de','da','do','dos') else w[:2])
    return n
v.loc[v.nome=='Carlos Kaiser','nota']=45  # o que nunca entrava em campo
cru=v; v=v.assign(nome=[curto(r) for r in v.itertuples()])
print('sem nome:',[(r.t,r.nome,P[r.t].get('compl'),P[r.t]['fonte']) for r in cru[v.nome==''].itertuples()][:6]); v=v[v.nome!='']
# mesmo código para a mesma pessoa nas duas épocas
ind=collections.defaultdict(dict)
for k,l in base.items():
    for x in l: ind[k][N(x[1])]=x[0]
ids={}
for r in v.itertuples():
    i=ind.get(f'{r.c}|{r.y}',{}).get(N(r.nome)); 
    if i: ids.setdefault(r.t,i)
prox={t:2*10**7+i for i,t in enumerate(sorted(P,key=lambda t:(P[t]['fonte'] not in('ficha','wd'),t)))}; cod=lambda t:ids.get(t,prox[t])
linha=lambda r,n:[cod(r.t),r.nome,r.pos,int(n),None if pd.isna(r.j) else int(r.j),None if pd.isna(r.j) else int(r.g),None,1]
COTA=dict(GOL=3,ZAG=6,LAT=5,MEI=8,ATA=7); comp=[];parc=[];fora=[]
for a,l in PT.items():
    for pos_,c in enumerate(l):
        q=v[(v.c==c)&(v.y==a)].sort_values('nota',ascending=False).drop_duplicates('nome'); q=pd.concat([g.head(COTA[p]) for p,g in q.groupby('pos')]) if len(q) else q
        k=q.pos.value_counts() if len(q) else {}
        if len(q)<11: fora.append((c,a,len(q))); continue
        ok=all(k.get(p,0)>=n for p,n in dict(GOL=1,ZAG=2,LAT=2,MEI=3,ATA=2).items()); (comp if ok else parc).append((c,a))
        b=round(3-5*pos_/max(len(l)-1,1))
        base[f'{c}|{a}']=sorted([linha(r,min(97,max(50,r.nota+b))) for r in q.itertuples()],key=lambda x:-x[3])
# completa 2003-2013
add=0; CX=collections.Counter()
for k in list(base):
    c,a=k.split('|'); a=int(a)
    if not 2003<=a<=2013: continue
    tem=[(set(w for w in N(x[1]).split() if len(w)>3),x[2],x[0]) for x in base[k]]
    for r in v[(v.c==c)&(v.y==a)].sort_values('nota',ascending=False).itertuples():
        w=set(w for w in N(r.nome).split() if len(w)>3)|({N(r.nome)} if len(N(r.nome))<=3 else set())
        w2=w|set(x for x in N(r.t).split() if len(x)>3)
        if (pd.isna(r.j) or r.j<15) and not(P[r.t]['fonte']=='fb' and len(base[k])<20) or any((w2&t and (p=='GOL')==(r.pos=='GOL')) or cod(r.t)==i for t,p,i in tem) or CX[k]>=12: continue
        base[k].append(linha(r,min(92,r.nota))); tem.append((w2,r.pos,cod(r.t))); add+=1; CX[k]+=1
    base[k].sort(key=lambda x:-x[3])
base={k:l for k,l in base.items() if len(l)>=16}  # elenco mínimo pedido
json.dump(base,open('out/elencos_novo.json','w'),ensure_ascii=False,allow_nan=False,separators=(',',':'))
json.dump(dict(completos=comp,parciais=parc,fora=fora),open('out/relatorio_novo.json','w'),ensure_ascii=False)
dec=lambda l:dict(sorted(collections.Counter(x[1]//10*10 for x in l).items()))
print('completos',dec(comp),'faltando posição',dec(parc),'fora',dec(fora),'| completados 2003-13:',add); print('total',len(base),sum(map(len,base.values())),os.path.getsize('out/elencos_novo.json'))
print('nota média 80-02',round(pd.Series([x[3] for k,l in base.items() if int(k[-4:])<2003 for x in l]).describe(),1).to_dict())
for k in('Flamengo|1981','Santos|2012','Flamengo|2009','Grêmio|1983','Bahia|1988','Coritiba|1985'): print(k,[tuple(x[1:4]) for x in base.get(k,[])][:22])
