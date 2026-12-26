"""Footballia -> por (clube, ano): pessoas com nome, nascimento, aparições e posição estimada pela camisa."""
import json,re,sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fbjogos import clube; from fichas import N
PAD={1:'GOL',2:'LAT',3:'ZAG',4:'ZAG',5:'MEI',6:'LAT',7:'ATA',8:'MEI',9:'ATA',10:'MEI',11:'ATA',12:'GOL',13:'ZAG',14:'MEI',15:'MEI',16:'ATA',17:'ATA',18:'ATA'}
MES={m:i+1 for i,m in enumerate('January February March April May June July August September October November December'.split())}
def le():
    L=json.load(open('fb/lista.json')); J=json.load(open('fb/jogos.json')); I={}
    for v in L.values():
        for u,data,_,_,_,temp,t in v['r']: I.setdefault(u,(data,temp,t))
    G=collections.defaultdict(lambda: collections.defaultdict(lambda: dict(n=0,tit=0,num=collections.Counter())))
    for u,E in J.items():
        data,temp,t=I[u]; m=re.search(r'(19|20)\d\d',temp or data); ad=int(re.search(r'(19|20)\d\d',data)[0]) if re.search(r'(19|20)\d\d',data) else int(m[0])
        cs=[clube(x) for x in t]
        if len(cs)!=2: continue
        for lado,s,o,num,slug,comp,nome,ida in E:
            if not cs[lado]: continue
            q=G[cs[lado],int(m[0])][slug]; q['n']+=1; q['tit']+=s=='s'; q['nome']=nome; q['compl']=comp
            if ida: q['nasc']=ad-ida
            q['num'][1 if s=='s' and o==0 else num or 0]+=3 if s=='s' else 1
    return G
from igual import igual
def casa(q,p): return igual(q,p)
if __name__=='__main__':
    from junta import junta
    G=le(); P,E=junta('out/fichas.json','wd','wp/membros.json','data/ipz/site/data/packs/br/index.json')
    ok=er=0; M=collections.Counter(); nov=0; tot=0; amb=0
    for (c,y),g in G.items():
        cand={t for d in(-1,0,1) for t in E.get((c,y+d),{})}
        for s,q in g.items():
            tot+=1; h=[t for t in cand if casa(q,P[t])]; amb+=len(h)>1
            if not h: nov+=1; continue
            pr=PAD.get(q['num'].most_common(1)[0][0]); r=P[h[0]]['pos']
            if pr and r: M[r,pr]+=1; ok+=pr==r; er+=pr!=r
    print('jogos lidos; clube-ano',len(G),'aparições de pessoas',tot,'já conhecidas',tot-nov,'novas',nov,'ambíguas',amb); print('acerto da camisa %.0f%%'%(100*ok/max(ok+er,1)),{k:v for k,v in M.most_common(18) if k[0]!=k[1]})
