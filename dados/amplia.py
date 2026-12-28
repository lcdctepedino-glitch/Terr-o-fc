"""Acrescenta a P (pessoas) e E (quem estava em cada clube-ano) as fichas em inglês e as escalações do Footballia."""
import sys,os,json,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fichas import N; from fbpos2 import le,casa,habito,estima
def nome_bom(q):
    """'T. Oliveira' -> 'Toninho Oliveira' (apelido entre aspas) ou o prenome do nome completo"""
    n,c=q['nome'].strip(),q['compl']; m=re.match(r'([A-ZÁÉÍÓÚÂÊÔÇ])\.\s*(.+)',n)
    if not n: return ' '.join(c.split()[:2])
    if not m: return n
    a=re.search(r'"([^"]+)"',c)
    if a and N(a[1])[:1]==N(m[1]): return a[1] if ' ' in a[1] else f'{a[1]} {m[2]}'
    w=next((w for w in c.split() if N(w)[:1]==N(m[1])),None); return f'{w} {m[2]}' if w else n
from igual import igual
mesma=lambda q,p: igual(q,p,True)
EX=[]; A0=1980; EXTRA=[]
def amplia(P,E):
    R=collections.Counter(); por=collections.defaultdict(set)
    for t,q in P.items():
        for c,*_ in q['p']: por[c].add(t)
    def poe(c,y,t,j,g,n):
        q=P[t]
        if A0<=y<=2026 and not(q['nasc'] and not 16<=y-q['nasc']<=43) and t not in E[c,y]: E[c,y][t]=dict(j=j,g=g,n=n); return 1
        return 0
    for t,f in [*json.load(open('out/fichas_en.json')).items(),*(i for a in EXTRA for i in json.load(open(a)).items())]:
        q=dict(f,compl=f.get('compl') or f['nome']); cs={c for c,*_ in f['p']}
        h=next((k for c in cs for k in sorted(por[c]) if casa(q,P[k])),None)
        if not h and t in P and P[t].get('nasc') and f['nasc'] and abs(P[t]['nasc']-f['nasc'])<=1: h=t
        if h:
            R['en casou']+=1; p=P[h]; p['caps']=max(p['caps'],f['caps']); p['pos']=p['pos'] or f['pos']; p['tam']=p['tam'] or f['tam']
        else:
            h='en:'+t; R['en nova']+=1; P[h]=dict(f,p=[],tudo=len(f['p']),fonte='en')
        for c,a,b,j,g in f['p']:
            if any(k==c and a<=e+1 and b>=i-1 for k,i,e,*_ in P[h]['p']): continue
            P[h]['p'].append((c,a,b,j,g)); por[c].add(h)
            for y in range(a,b+1): R['en ano']+=poe(c,y,h,j,g,b-a+1)
    G=le(); A={}
    for (c,y),g in sorted(G.items()):
        for s,q in g.items():
            perto={t for d in(-1,0,1) for t in E.get((c,y+d),{})}
            h=next((t for t in sorted(perto) if mesma(q,P[t])),None) or next((t for t in sorted(por[c]) if casa(q,P[t])),None)
            if h: A[c,y,s]=h
    V=habito(G,A,P); est={}
    for (c,y),g in sorted(G.items()):
        for s,q in g.items():
            t=A.get((c,y,s))
            if not t:
                t='fb:'+s
                if t not in P: P[t]=dict(nome=nome_bom(q),compl=q['compl'],nasc=q.get('nasc'),pos=None,caps=0,tam=0,p=[],tudo=0,fonte='fb',votos=collections.Counter()); R['fb nova']+=1
                p=P[t]; e=estima(q,c,y,V)
                if e: p['votos'][e]+=q['n']
                p['pos']=p['votos'].most_common(1)[0][0] if p['votos'] else None; p['tam']=max(p['tam'],1500 if q['tit']>=3 else 700); por[c].add(t)
            else: R['fb casou']+=1
            R['fb ano']+=poe(c,y,t,None,None,1)
    # no mesmo elenco, uma pessoa só: fica a ficha mais rica
    rico=lambda t:(P[t]['fonte']=='ficha',P[t]['tam'],t)
    for k,v in E.items():
        if k[1]>2013: continue
        l=sorted(v,key=rico,reverse=True)
        for i,a in enumerate(l):
            for b in l[i+1:]:
                if a in v and b in v and igual(P[a],P[b],True):
                    if not v[a]['j'] and v[b]['j']: v[a]=v[b]
                    P[a]['caps']=max(P[a]['caps'],P[b]['caps']); P[a]['pos']=P[a]['pos'] or P[b]['pos']; del v[b]; R['repetidos']+=1; EX.append((P[a]['nome'],P[a]['nasc'],P[b]['nome'],P[b]['nasc'],k))
    print('amplia',dict(R)); return P,E
