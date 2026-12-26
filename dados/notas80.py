"""Nota estimada pela carreira. Treina com quem já tem nota (2003-2026) e aplica em quem não tem."""
import sys,os,json,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from junta import junta; from fichas import N
MG=dict(GOL=0,ZAG=.05,LAT=.04,MEI=.12,ATA=.32)
F=['jpa','gpj','caps','tam','anos','jt']
def tabela():
    P,E=junta('out/fichas.json','wd','wp/membros.json','data/ipz/site/data/packs/br/index.json')
    from amplia import amplia; P,E=amplia(P,E)
    # a página do Romário abre com a ficha de senador; dados de seleção lançados à mão
    P['Romário'].update(caps=70,tam=9000)
    L=[]
    for (c,y),v in E.items():
        for t,o in v.items():
            q=P[t]
            if not q['pos'] or not q['nome']: continue
            j=o['j'] if o['j'] else None; g=o['g'] or 0
            L.append(dict(t=t,c=c,y=y,nome=q['nome'],pos=q['pos'],nasc=q['nasc'],j=j,g=g if j else None,n=o['n'],
              jpa=min((j or 12)/o['n'],70)**.5,gpj=(g+40*MG[q['pos']])/((j or 0)+40),caps=np.log1p(q['caps']),tam=np.log1p(q['tam']/1000),anos=min(o['n'],8),jt=np.log1p(j or 8)))
    return pd.DataFrame(L),P,E
PESO=dict(GOL=(1.0,0,.6,.6),ZAG=(1.0,.15,.6,.5),LAT=(1.0,.2,.5,.6),MEI=(1.0,.3,.4,.7),ATA=(1.0,.6,.4,.7))  # seleção, gols, jogos no clube, relevância
def formula(v):
    v=v.copy(); z=lambda s:(s-s.groupby(v.pos).transform('mean'))/s.groupby(v.pos).transform('std').replace(0,1)
    Z=[z(v.caps),z(v.gpj).clip(-1.5,2),z(v.jt),z(v.tam).clip(-2,2.5)]; v['b']=sum(v.pos.map(lambda p,i=i:PESO[p][i])*Z[i] for i in range(4))
    id_=(v.y-v.nasc).fillna(26); v['b']-=((22-id_).clip(0)*.28+(id_-33).clip(0)*.18)  # garoto ou veterano rende menos naquele ano
    v['nota']=(69+z(v.b)*8).clip(50,97).round().astype(int); return v
if __name__=='__main__':
    d,P,E=tabela(); v=formula(d[d.y<=2002])
    for t in('Zico','Sócrates','Romário','Taffarel','Roberto Dinamite','Reinaldo Lima','Reinaldo'): print(t,{k:P[t][k] for k in('caps','tam','pos','nasc')} if t in P else None)
    print(v.groupby('pos').nota.describe().round(1)[['count','min','max']])
    for c,y in(('Flamengo',1981),('Corinthians',1982),('Atlético-MG',1980),('São Paulo',1992),('Vasco',2000),('Santos',1983),('Internacional',1980)): print(c,y,[(r.nome,r.pos,r.nota,r.j) for r in v[(v.c==c)&(v.y==y)].nlargest(16,'nota').itertuples()])
