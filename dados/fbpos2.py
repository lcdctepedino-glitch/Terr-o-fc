import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fbpos import *
def habito(G,achado,P):
    """votos (clube, ano, camisa) -> posição, por jogadores de posição conhecida"""
    V=collections.defaultdict(collections.Counter)
    for (c,y),g in G.items():
        for s,q in g.items():
            r=achado.get((c,y,s)); r=r and P[r]['pos']
            if r:
                for k,n in q['num'].items():
                    if k and k<=11: V[c,y,k][r]+=min(n/3,3); V[0,0,k][r]+=.02*n
                    elif k: V[0,0,k][r]+=.05*n
    return V
def estima(q,c,y,V,fora=None):
    S=collections.Counter()
    for k,n in q['num'].items():
        if not k: continue
        if k==1: S['GOL']+=3*n; continue
        v=collections.Counter({PAD.get(k,'MEI'):1.0})
        for p,x in V[0,0,k].items(): v[p]+=2*x/max(sum(V[0,0,k].values()),1)
        if k<=11:
            for d,w in((0,1),(-1,.6),(1,.6),(2,.3),(-2,.3)):
                for p,x in V.get((c,y+d,k),{}).items(): v[p]+=w*x
            if fora: # tira o próprio voto
                v[fora]-=min(n/3,3)
        v['GOL']=0; t=sum(max(x,0) for x in v.values()) or 1
        for p,x in v.items(): S[p]+=n*max(x,0)/t
    return S.most_common(1)[0][0] if S else None
if __name__=='__main__':
    from junta import junta
    G=le(); P,E=junta('out/fichas.json','wd','wp/membros.json','data/ipz/site/data/packs/br/index.json'); A={}; nov=[]
    for (c,y),g in G.items():
        cand={t for d in(-1,0,1) for t in E.get((c,y+d),{})}
        for s,q in g.items():
            h=[t for t in cand if casa(q,P[t])]
            if h: A[c,y,s]=h[0]
            else: nov.append((c,y,q['nome'],q['compl'],q.get('nasc'),q['n'],[ (P[t]['nome'],P[t]['nasc']) for t in cand if N(P[t]['nome']).split()[:1]==N(q['nome']).split()[-1:]][:3]))
    V=habito(G,A,P); M=collections.Counter()
    for (c,y,s),t in A.items():
        r=P[t]['pos']; e=estima(G[c,y][s],c,y,V,r) if r else None
        if e: M[r,e]+=1
    ok=sum(n for (a,b),n in M.items() if a==b); print('acerto %.0f%% de %d'%(100*ok/sum(M.values()),sum(M.values())),[(k,v) for k,v in M.most_common(20) if k[0]!=k[1]][:9])
    print('novos',len(nov),'com xará no clube',sum(bool(x[6]) for x in nov)); 
    for x in [x for x in nov if x[6]][:14]+[x for x in nov if not x[6]][::45]: print(x)
