import sys,os,json,collections
sys.path.insert(0,'src'); sys.argv[0]='src/x'
from junta import junta; from amplia import amplia; from fichas import N; from cobertura import AL
P,E=junta('out/fichas.json','wd','wp/membros.json','data/ipz/site/data/packs/br/index.json')
F=json.load(open('out/fichas.json')); F.update(json.load(open('out/fichas_g.json'))); EN=json.load(open('out/fichas_en.json'))
p0={t:list(q['p']) for t,q in P.items()}
P,E=amplia(P,E)
print('Kaká',P['Kaká']['p']); print('wd?',[x for x in p0['Kaká']])
for t,f in EN.items():
    if any(x[0]=='Flamengo' and x[3]==59 for x in f['p']): print('EN',t,f)
# passagem que a ficha principal não tem e que cai em anos em que ela diz que o jogador estava em outro clube
d=json.load(open('/home/user/terrao-fc/elencos.json')); L=collections.defaultdict(list)
for k,l in d.items():
    for x in l:
        if len(x)>7: L[N(x[1])].append((k,x))
out=[]
for t,q in P.items():
    if t not in F: continue
    f=F[t]['p']; meus={AL.get(N(c)) for c,*_ in f}
    for c,a,b,j,g in q['p']:
        if c in meus: continue
        conf=[(c2,i,e) for c2,i,e,*_ in f if i<=b and e>=a]
        tot=[y for y in range(a,b+1) if any(i<=y<=e for _,i,e in conf)]
        alvo=[k for k,x in L.get(N(q['nome']),[]) if k[:-5]==c and a<=int(k[-4:])<=b]
        if alvo: out.append((t,q['nome'],q['nasc'],c,a,b,j,g,'en/wd' ,'conflito' if tot else 'sem conflito',conf[:4],alvo))
json.dump(out,open('out/intrusos.json','w'),ensure_ascii=False)
print(len(out)); [print(*o,sep=' | ') for o in out]
