"""Clubes brasileiros de 1950 a 1979 -> out/antes80.json. Mesmas fontes e mesma fórmula de 1980-2002, com a escala refeita só entre os jogadores desta época."""
import sys,os,json,re,glob,collections,numpy as np,pandas as pd
sys.path.insert(0,'src'); sys.argv[0]='src/x'
from fichas import N; from junta import junta; from cobertura import AL; import amplia as am, notas80; from igual import igual,T
import fichas_en
R={}
for a in sorted(glob.glob('wpv/p*.json')):
    for t,s in json.load(open(a)).items():
        f=fichas_en.ficha(t,s)
        if f and f['p']: R[t]=f
json.dump(R,open('out/fichas_v.json','w'),ensure_ascii=False); print('fichas novas',len(R))
P,E=junta('out/fichas.json','wd','wp/membros.json','data/ipz/site/data/packs/br/index.json',1950,1979)
am.A0=1950; am.EXTRA=['out/fichas_v.json']; P,E=am.amplia(P,E)
F=json.load(open('out/fichas.json')); F.update(json.load(open('out/fichas_g.json')))
# passagem que só outra fonte traz, em ano em que a ficha em português põe o jogador em outro clube, não vale
fora=0
for (c,y),v in E.items():
    for t in list(v):
        if t not in F or not F[t]['p']: continue
        f=F[t]['p']
        if any(AL.get(N(x[0]))==c or N(c).split()[0] in N(x[0]) for x in f): continue
        if any(x[1]<=y<=x[2] for x in f): del v[t]; fora+=1
print('passagens contraditas',fora)
# fichas que o leitor não entende (Pelé abre com a ficha de ministro); jogos pela seleção lançados à mão
P['Pelé'].update(caps=92,tam=16000,pos='ATA',nasc=1940); P['Carlos Alberto Torres'].update(caps=max(53,P['Carlos Alberto Torres']['caps'])); MG=notas80.MG; L=[]
for (c,y),v in E.items():
    if not 1950<=y<=1979: continue
    for t,o in v.items():
        q=P[t]
        if not q['pos'] or not q['nome'] or c in('São Caetano','Gama','Criciúma','União São João','Paraná'): continue
        j=o['j'] or None; g=o['g'] or 0
        L.append(dict(t=t,c=c,y=y,nome=q['nome'],pos=q['pos'],nasc=q['nasc'],j=j,g=g if j else None,n=o['n'],jpa=0,gpj=(g+40*MG[q['pos']])/((j or 0)+40),caps=np.log1p(q['caps']),tam=np.log1p(q['tam']/1000),anos=min(o['n'],8),jt=np.log1p(j or 8)))
v=notas80.formula(pd.DataFrame(L))
def curto(r):
    n=re.sub(r'\s*\(.*','',r.nome).strip(); n=re.sub(r'\s+',' ',re.sub(r'[^\x00-\u024f]+','',n)).strip()
    if P[r.t]['fonte']!='ficha':
        w=n.split()
        if len(w)>2: n=' '.join(w[:3] if w[1].lower() in('de','da','do','dos') else w[:2])
    return {'Mané Garrincha':'Garrincha','José Ely de Miranda':'Zito'}.get(n,n)
v['nome']=[curto(r) for r in v.itertuples()]; v=v[v.nome!='']
# mesma pessoa em duas fichas, conferido no olho: (clube, nome que sai, nome que fica)
for c,sai,fica,novo in(('Botafogo','Fred Rodrigues','Fred','Fred'),('Flamengo','Fred Rodrigues','Fred','Fred'),('Botafogo','Gil','Búfalo Gil','Búfalo Gil'),('Fluminense','Gil','Búfalo Gil','Búfalo Gil'),('Corinthians','Geraldo Manteiga','Geraldão','Geraldão'),('Fluminense','Mickey','Adalberto','Mickey'),('São Paulo','Mickey','Adalberto','Mickey'),('Fluminense','Pintinho','Carlos Alberto Pintinho','Carlos Alberto Pintinho'),('Internacional','Bira Burro','Bira','Bira'),('Palmeiras','Julinho','Julinho Botelho','Julinho Botelho'),('Portuguesa','Julinho','Julinho Botelho','Julinho Botelho')):
    q=v[(v.c==c)&(v.nome==fica)]; anos=set(q.y); v=v[~((v.c==c)&(v.nome==sai)&v.y.isin(anos))]; v.loc[(v.c==c)&v.nome.isin([fica,sai]),'nome']=novo
base=json.load(open('/home/user/terr-o-fc/elencos.json')); base={k:l for k,l in base.items() if int(k[-4:])>=1980}
# mesmo código do jogador que continuou depois de 1980: mesmo clube, mesmo nome, até 3 anos de distância
cod={}
for k,l in base.items():
    c,a=k.split('|')
    if int(a)<=1983:
        for x in l: cod.setdefault((c,N(x[1])),x[0])
ids={}
for r in v[v.y>=1977].itertuples():
    i=cod.get((r.c,N(r.nome)))
    if i: ids.setdefault(r.t,i)
prox={t:25*10**6+i for i,t in enumerate(sorted(P))}; COTA=dict(GOL=3,ZAG=6,LAT=5,MEI=8,ATA=8); o={}; rel=[]
for (c,y),q in v.groupby(['c','y']):
    q=q.sort_values('nota',ascending=False).drop_duplicates('nome'); q=pd.concat([g.head(COTA[p]) for p,g in q.groupby('pos')]); k=q.pos.value_counts()
    # 16 no mínimo; quem não fecha uma formação serve na escolha e não vira adversário
    if len(q)<16: rel.append((c,y,len(q),dict(k))); continue
    o[f'{c}|{y}']=sorted([[ids.get(r.t,prox[r.t]),r.nome,r.pos,int(r.nota),None if pd.isna(r.j) else int(r.j),None if pd.isna(r.j) else int(r.g),None,1] for r in q.itertuples()],key=lambda x:-x[3])
json.dump(o,open('out/antes80.json','w'),ensure_ascii=False,allow_nan=False,separators=(',',':'))
print('elencos',len(o),'cartas',sum(map(len,o.values())),os.path.getsize('out/antes80.json')); C=collections.defaultdict(list)
for k in o: C[k[:-5]].append(int(k[-4:]))
for c in sorted(C,key=lambda c:-len(C[c])): print(c,len(C[c]),sorted(C[c]))
print('quase',[x[:3] for x in rel if x[2]>=13])
if __name__=='__main__':
    for k in('Santos|1962','Botafogo|1962','Cruzeiro|1966','Palmeiras|1972','Internacional|1975','Vasco|1950','Flamengo|1955','Botafogo|1968','São Paulo|1957','Atlético-MG|1971'): print(k,[(x[1],x[2],x[3]) for x in o.get(k,[])])
    t=v.sort_values('nota',ascending=False).drop_duplicates('t'); print([(r.nome,r.c,r.y,r.nota) for r in t.head(60).itertuples()])
    r=collections.defaultdict(set); por={(r_.c,r_.y,r_.nome):r_.t for r_ in v.itertuples()}
    for k,l in o.items():
        c,y=k.split('|')
        for i,x in enumerate(l):
            for z in l[i+1:]:
                A,B=P[por[c,int(y),x[1]]],P[por[c,int(y),z[1]]]; a,b=set(N(x[1]).split()),set(N(z[1]).split()); ca,cb=T(A.get('compl') or A['nome']),T(B.get('compl') or B['nome'])
                if (x[2]=='GOL')==(z[2]=='GOL') and (a<b or b<a or (A['nasc'] and A['nasc']==B['nasc'] and len(ca&cb)>=2)): r[(c,x[1],A.get('compl'),A['nasc'],x[4],A['fonte'],'//',z[1],B.get('compl'),B['nasc'],z[4],B['fonte'])].add(int(y))
    print(len(r),'pares parecidos'); [print(*k,min(q),max(q)) for k,q in r.items()]
    print('=== travados por posição')
    for c,y,n,k in rel:
        if n>=16:
            sem=[(P[t]['nome'],P[t]['fonte'],t) for t in E[c,y] if not P[t]['pos']]; print(c,y,n,k,'sem pos:',sem[:8])
    for c,y in(('Internacional',1975),('Vasco',1950),('Botafogo',1958),('Grêmio',1968),('Bahia',1959)): print(c,y,[(x.nome,x.pos) for x in v[(v.c==c)&(v.y==y)].itertuples()])
    tot=[(c,y,len(E[c,y])) for c,y in E if 1950<=y<=1979]
    sp=collections.Counter(t for c,y in E if 1950<=y<=1979 for t in E[c,y] if not P[t]['pos']); print('sem posição',len(sp),[(P[t]['nome'],P[t]['fonte'],n) for t,n in sp.most_common(40)])
