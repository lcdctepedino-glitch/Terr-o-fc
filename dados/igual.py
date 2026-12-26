"""Duas fichas são a mesma pessoa? O nome completo decide; tolera só grafia."""
import re,difflib,sys,os,functools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fichas import N
@functools.lru_cache(None)
def g(w):
    for a,b in(('ph','f'),('th','t'),('y','i'),('z','s'),('w','v'),('k','c')): w=w.replace(a,b)
    w=re.sub(r'(.)\1','\\1',w); return re.sub(r'[eio]s?$','',w) if len(w)>4 else w
@functools.lru_cache(None)
def T(n): return frozenset(g(w) for w in N(n).split() if len(w)>2 and w not in('dos','das','del','filho','junior','neto'))
COMUM=frozenset(g(w) for w in 'silva santos souza sousa oliveira pereira costa lima ferreira alves'.split())
def igual(a,b,clube=False):
    """clube=True: os dois estavam no mesmo clube na mesma época"""
    na,nb=a.get('nasc'),b.get('nasc'); d=abs(na-nb) if na and nb else None
    if d is not None and d>(4 if clube else 1): return False
    if a.get('pos') and b.get('pos') and (a['pos']=='GOL')!=(b['pos']=='GOL'): return False
    ca,cb=T(a.get('compl') or ''),T(b.get('compl') or ''); xa,xb=T(a['nome']),T(b['nome']); ap=N(a['nome'])==N(b['nome']) or difflib.SequenceMatcher(None,N(a['nome']),N(b['nome'])).ratio()>=.88
    if len(ca)<2 and len(xa)>=2: ca=xa
    if len(cb)<2 and len(xb)>=2: cb=xb
    if len(ca)>=2 and len(cb)>=2:
        i=ca&cb; m=min(len(ca),len(cb)); perto=d is not None and d<=1
        raro=lambda x:not x&COMUM
        # o nome de campo de um está inteiro no nome completo do outro
        ap2=any(len(x)>=2 and x<=y and (d==0 or d is None or raro(x)) for x,y in((xa,cb),(xb,ca)))
        if ap and clube and d is not None and d>1 and not raro(i): return False
        if len(i)==m and (ap or ap2) and (perto or clube): return True
        if len(i)==m and m>=3 and perto and d==0: return True
        return bool(ap and i and perto and len(i)/m>=.5)
    return bool(ap and (d==0 or (clube and (d is None or d<=4))))
if __name__=='__main__':
    p=lambda n,c,y,pos=None:dict(nome=n,compl=c,nasc=y,pos=pos)
    for r,c,a,b in[(1,1,p('Cantareli','Antônio Luís Cantareli',1953,'GOL'),p('Cantarele','Antônio Luiz Cantarele',1953,'GOL')),(1,1,p('João Leite da Silva Neto','',1955,'GOL'),p('João Leite','',None,'GOL')),(1,1,p('Erivélto','Erivélto Martins',1954),p('Erivélton','Erivélton Martins',1955)),(0,0,p('Carlos','Carlos Roberto Gallo',1956,'GOL'),p('Carlos Roberto','Carlos Roberto da Silva',1956,'MEI')),(0,1,p('Silva','Carlos José Souza Silva',1974),p('Marcelo Ramos','Marcelo Silva Ramos',1973)),(0,1,p('Zé Carlos','José Carlos Conceição dos Anjos',1965),p('Pintado','Luís Carlos de Oliveira Preto',1965)),(1,1,p('Humberto','Carlos Humberto Suzigan',1953),p('Humberto Suzigan','',1956)),(0,1,p('Gilberto Silva','Gilberto Aparecido da Silva',1976),p('Gilberto','Gilberto da Silva Melo',1976)),(1,1,p('Tadeu','Luís Tadeu Silva',1957),p('Tadeu','Luiz Tadeu da Silva',1958)),(0,1,p('Baiano','Dermival Almeida Lima',1978),p('Serginho Baiano','',1978)),(0,1,p('Careca','Antônio de Oliveira Filho',1960),p('Toninho Oliveira','Antônio de Oliveira Filho',1959)),(0,1,p('Mineiro','Carlos Luciano da Silva',1975),p('Triguinho','Luciano da Silva',1979)),(1,0,p('R. Galaxe','Rubens Márcio Cordeiro Galaxe',1952),p('Rubens Galaxe','Rubens Galaxe',1952))]:
        print('ok ' if bool(r)==igual(a,b,bool(c)) else 'ERRO',a['nome'],'/',b['nome'])
