"""Junta fichas da Wikipédia e Wikidata: quem estava em cada clube em cada ano."""
import sys,json,glob,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0])))
from fichas import N; from cobertura import AL
PW={'Q193592':'MEI','Q336286':'ZAG','Q280658':'ATA','Q201330':'GOL','Q8025128':'LAT','Q90173132':'MEI'}
def junta(fich,wd,membros,ix,a0=1980,a1=2026):
    F=json.load(open(fich)); M=json.load(open(membros))
    if os.path.exists('out/fichas_g.json'):   # goleiros ficam em categoria própria
        for t,f in json.load(open('out/fichas_g.json')).items(): F[t]=dict(f,pos='GOL')
    fem={t for c,v in M.items() if 'feminino' in c for t in v}
    nomeq={c[3]:c[0] for c in json.load(open(ix))['clubs']}
    P={t:dict(f,p=[(AL.get(N(c)),a,b,j,g) for c,a,b,j,g in f['p'] if AL.get(N(c))],tudo=len(f['p']),fonte='ficha') for t,f in F.items() if t not in fem}
    BR={'Clube Atlético Mineiro':'Atlético-MG','América Mineiro':'América-MG','Club Athletico Paranaense':'Athletico-PR','Associação Portuguesa de Desportos':'Portuguesa','E.C. Vitória':'Vitória','Clube do Remo':'Remo'}
    for f in glob.glob(wd+'/Q*.json'):
        n=nomeq[os.path.basename(f)[:-5]]; c=BR.get(n) or next((v for k,v in sorted(AL.items(),key=lambda x:-len(x[0])) if ' '+k+' ' in ' '+N(n)+' '),None)
        if not c or ('Botafogo Futebol' in n): continue
        for x in json.load(open(f)):
            t=x.get('pt') or x['p'].split('/')[-1]
            if t in fem: continue
            q=P.setdefault(t,dict(nome=x.get('nome',''),nasc=None,pos=None,caps=0,tam=0,p=[],tudo=0,fonte='wd'))
            if not q['pos']: q['pos']=PW.get(x.get('pos','').split('/')[-1])
            if not q['nasc'] and x.get('nasc','')[:4].isdigit(): q['nasc']=int(x['nasc'][:4])
            if not x.get('i','')[:4].isdigit(): continue
            a=int(x['i'][:4]); b=int(x['f'][:4]) if x.get('f','')[:4].isdigit() else a
            if any(k==c and a<=e+1 and b>=i-1 for k,i,e,_,_ in q['p']): continue   # a ficha já diz
            q['p'].append((c,a,b,*[int(float(x[k])) if k in x else None for k in 'jg']))
    E=collections.defaultdict(dict)
    for t,q in P.items():
        for c,a,b,j,g in q['p']:
            for y in range(max(a,a0),min(b,a1)+1):
                if q['nasc'] and not 16<=y-q['nasc']<=43: continue
                o=E[c,y].get(t); 
                if not o or (o['j'] or 0)<(j or 0): E[c,y][t]=dict(j=j,g=g,n=b-a+1)
    return P,E
if __name__=='__main__':
    P,E=junta('out/fichas.json','wd','wp/membros.json','data/ipz/site/data/packs/br/index.json')
    print('pessoas',len(P),'sem posição',sum(not q['pos'] for q in P.values()))
    C=collections.defaultdict(dict)
    for (c,y),v in E.items():
        k=collections.Counter(P[t]['pos'] for t in v); C[c][y]=f"{sum(v2 for p,v2 in k.items() if p)}{'' if k['GOL']>=1 and k['ZAG']>=2 and k['LAT']>=1 and k['MEI']>=2 and k['ATA']>=1 else '*'}"
    print('* = falta posição\nclube',*range(1980,2003,2))
    for c in C: print(c,*[C[c].get(y,'0') for y in range(1980,2003,2)])
