"""Junta 2003-2013. Nota: regressão treinada em 2014-2024, onde existem as duas bases."""
import sys,json,re,unicodedata,numpy as np,pandas as pd
perf,prof,full,cart,saida=sys.argv[1:]
N=lambda s:re.sub(r'[^a-z ]','',unicodedata.normalize('NFD',str(s)).encode('ascii','ignore').decode().lower()).strip()
p=pd.read_csv(perf,low_memory=False); p=p[(p.competition_id=='BRA1')&(p.nb_on_pitch>0)].copy()
p['ano']=p.season_name.astype(int); p=p[p.ano.between(2003,2025)]
pr=pd.read_csv(prof,low_memory=False).drop_duplicates('player_id').set_index('player_id')
p['nome']=p.player_id.map(pr.player_name).astype(str).str.replace(r'\s*\(\d+\)$','',regex=True)
def pos(s):
    s=str(s)
    if 'Goalkeeper' in s: return 'GOL'
    if 'Back' in s: return 'ZAG' if 'Centre' in s else 'LAT'
    if s.startswith('Midfield'): return 'MEI'
    if s.startswith('Attack'): return 'ATA'
p['pos']=p.player_id.map(pr.position).map(pos)
# a fonte traz a posição do fim da carreira; estes jogavam em outra
p['pos']=p.player_id.map({68290:'ATA',145707:'LAT',159372:'MEI'}).fillna(p.pos)
f=pd.read_csv(full); f['ano']=pd.to_datetime(f.data,dayfirst=True).dt.year
# campanha por clube e ano (2020 entrou por 2021; fora do treino)
h=pd.concat([f.rename(columns={'mandante':'c','mandante_Placar':'gp','visitante_Placar':'gc'})[['ano','c','gp','gc']],f.rename(columns={'visitante':'c','visitante_Placar':'gp','mandante_Placar':'gc'})[['ano','c','gp','gc']]])
h['pts']=np.where(h.gp>h.gc,3,np.where(h.gp==h.gc,1,0)); h=h.groupby(['ano','c'])[['pts','gc']].mean().reset_index()
print([c for c in h.c.unique() if 'ota' in c or 'meric' in c or c=='CSA']); CL=sorted(h.c.unique())
A={'botafogo de futebol':'Botafogo-RJ','centro sportivo alagoano':'CSA','america fc':'America-RN','athletico paranaense':'Athletico-PR','club athletico paranaense':'Athletico-PR','atletico paranaense':'Athletico-PR','clube atletico mineiro':'Atletico-MG','atletico mineiro':'Atletico-MG','atletico goianiense':'Atletico-GO','atletico clube goianiense':'Atletico-GO','america mineiro':'America-MG','america futebol clube mg':'America-MG','red bull bragantino':'Bragantino','ca bragantino':'Bragantino'}
def clube(t):
    n=N(t)
    for k,v in A.items():
        if k in n: v=N(v); break
    else: v=None
    for c in sorted(CL,key=len,reverse=True):
        if v==N(c) or (v is None and N(c) in n): return c
m={t:clube(t) for t in p.team_name.unique()}; print('sem clube:',[t for t,v in m.items() if v is None]); print({t:v for t,v in m.items() if v})
p['c']=p.team_name.map(m); p=p[p.c.notna()&p.pos.notna()]
p=p.groupby(['ano','c','player_id','nome','pos'])[['nb_on_pitch','goals','assists']].sum().reset_index().rename(columns={'nb_on_pitch':'j'})
p=p.merge(h,on=['ano','c'],how='left'); print('sem campanha',p.pts.isna().sum()); p=p[(p.j>=5)&p.pts.notna()]
total=f.groupby('ano').rodata.max(); p['pj']=p.j/p.ano.map(total)
for s,k in(('goals','g'),('assists','a')):
    r=p.groupby(['pos']).apply(lambda q:q[s].sum()/q.j.sum(),include_groups=False); p[k]=(p[s]+8*p.pos.map(r))/(p.j+8)
d=json.load(open(cart)); rot={N(k.split('|')[0]):k.split('|')[0] for k in d}
par={}; nota={}
for k,l in d.items():
    c,a=k.split('|')
    for x in l: nota[(int(a),N(c),N(x[1]))]=(x[3],x[0],x[2])
p['k']=[nota.get((a,N(c),N(n))) for a,c,n in zip(p.ano,p.c,p.nome)]
t=p[p.k.notna()&(p.ano!=2020)&p.ano.between(2014,2024)].copy(); t['y']=t.k.str[0]; ids=dict(zip(p[p.k.notna()].player_id,p[p.k.notna()].k.str[1]))
F=['pj','g','a','pts','gc']; o=[]
for q in('GOL','ZAG','LAT','MEI','ATA'):
    s=t[(t.pos==q)&(t.k.str[2]==q)]; X=lambda z:np.c_[np.ones(len(z)),z[F]]
    tr=s.ano<2022; w=np.linalg.lstsq(X(s[tr]),s.y[tr].astype(float),rcond=None)[0]
    print(q,len(s),'correlação em anos não vistos',round(np.corrcoef(X(s[~tr])@w,s.y[~tr].astype(float))[0,1],2))
    w=np.linalg.lstsq(X(s),s.y.astype(float),rcond=None)[0]
    v=p[(p.pos==q)&(p.ano<2014)].copy(); v['b']=X(v)@w; o.append(v)
v=pd.concat(o); g=v.groupby('pos').b
v['nota']=(70+(v.b-g.transform('mean'))/g.transform('std')*7.5).clip(50,97).round().astype(int)
novo=0;fora=[]
AC={'atleticomg':'Atlético-MG','atleticogo':'Atlético-GO','americamg':'América-MG','nautico':'Náutico','santo andre':'Santo André','sao caetano':'São Caetano','botafogorj':'Botafogo'}
for (a,c),q in v.groupby(['ano','c']):
    if len(q)<8: fora.append(f'{c} {a}:{len(q)}'); continue
    d[f'{rot.get(N(c),AC.get(N(c),c))}|{a}']=[[int(ids.get(r.player_id,r.player_id+10**7)),r.nome,r.pos,int(r.nota),int(r.j),int(r.goals),int(r.assists)] for r in q.sort_values('nota',ascending=False).itertuples()]; novo+=1
json.dump(d,open(saida,'w'),ensure_ascii=False,separators=(',',':'))
print('novos',novo,'cartas novas',sum(len(l) for k,l in d.items() if int(k[-4:])<2014),'total',len(d),sum(map(len,d.values()))); print('fora:',fora)
print(sorted({k.split('|')[0] for k in d}))
print('por ano',pd.Series([k[-4:] for k in d]).value_counts().sort_index().loc[:'2013'].to_dict())
for k in('Santos|2012','Santos|2010','Flamengo|2009','Cruzeiro|2003','São Paulo|2006','Corinthians|2005'): print(k,[tuple(x[1:4]) for x in d.get(k,[])][:14])
