import sys,json,re,collections
sys.path.insert(0,'src'); sys.argv[0]='src/x'
from fichas import N; from cobertura import AL; from fbpos2 import le
G=le(); fb=collections.defaultdict(set)
for (c,y),g in G.items():
    for s,q in g.items(): fb[c,y]|={N(q['nome']),N(q.get('compl') or '')}
F=json.load(open('out/fichas.json')); F.update(json.load(open('out/fichas_g.json')))
MAN=[(r'atl\w*etico \(?pr|athletico|atl\w*etico paranaense','Athletico-PR'),(r'atletico \(?mg|atletico mineiro','Atlético-MG'),(r'atletico \(?go','Atlético-GO'),(r'america \(?rj','América-RJ'),(r'botafogo \(','Botafogo')]
def clube(n):
    a=re.sub(r'[^\w()]+',' ',N(n)).strip()
    for r,c in MAN:
        if re.match(r,a): return c
    b=re.sub(r'\(.*?\)',' ',n); b=re.sub(r'\b(FC|EC|SC|AD|SE|CR|FR|AC|FBPA|EC)\b',' ',b); b=re.sub(r'\s+',' ',b).strip()
    return AL.get(N(b)) or AL.get(N(n))
d=json.load(open('out/elencos_927.json')); sai=[];fica=[]
for t,nome,nasc,c,a,b,j,g,_,cf,conf,alvo in json.load(open('out/intrusos.json')):
    f=F[t]['p']; anos=range(a,b+1)
    if any((clube(x[0])==c or N(x[0])==N(c) or (nome=='Deola' and c in x[0])) and x[1]<=b+1 and x[2]>=a-1 for x in f): fica.append((nome,c,a,b,'ficha confirma')); continue
    cob=[y for y in anos if any(x[1]<=y<=x[2] for x in f)]
    if not(len(cob)>=2 or len(cob)==len(anos)): fica.append((nome,c,a,b,'sem contradição')); continue
    for k in alvo:
        if any({N(nome),N(F[t].get('compl') or '-')}&fb[c,y] for y in(int(k[-4:]),)): fica.append((nome,k,'escalação confirma')); continue
        l=d.get(k,[]); x=[x for x in l if N(x[1])==N(nome) and len(x)>7]
        if len(x)==1: l.remove(x[0]); sai.append((nome,k,[z[0] for z in f if z[1]<=int(k[-4:])<=z[2]]))
menos=[k for k in d if len(d[k])<16]; [d.pop(k) for k in menos]
print('tirados',len(sai)); [print('  ',*s) for s in sai]; print('ficam',*fica,sep='\n  '); print('abaixo de 16',menos,'| elencos',len(d),'cartas',sum(map(len,d.values())))
print('Kaká',[k for k,l in d.items() for x in l if x[1]=='Kaká'])
json.dump(d,open('/home/user/terrao-fc/elencos.json','w'),ensure_ascii=False,allow_nan=False,separators=(',',':'))
