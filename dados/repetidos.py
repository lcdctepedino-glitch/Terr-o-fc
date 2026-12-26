"""Junta a mesma pessoa que aparece duas vezes no elenco. Corrige direto o arquivo do jogo."""
import json,re,unicodedata as u,collections,sys
N=lambda s:u.normalize('NFD',s).encode('ascii','ignore').decode().lower()
d=json.load(open('out/elencos_928.json')); log=open('out/m.txt').read()
NAO={tuple(x.split('/')) for x in '''Julio César Barbosa/César;Gilson Gênio/Gilcimar;Oliveira/Luiz Carlos;Rafael Miranda/Rafael Moura;Silva/Bruno;Richarlyson/Alecsandro;Lucas/Lucas Lima;Rubens Júnior/Edílson;Viola/Gralak;Edílson/Mirandinha;Carlos Tevez/Carlos Alberto;Leonardo/Leandro Donizete;Rafinha/Rafa Silva;Seixas/Carlinhos Sabiá;Eliandro/Dudu;Fábio/Rafael;Éverton Silva/Éverton;Jadilson/Marcelo Silva;Guilherme Biteco/Matheus Biteco;Careca/Toninho Oliveira;Balalo/Luís Carlos;Luís Carlos Winck/Luís Carlos;Fabiano Souza/Alberto;Diego Barcellos/Diogo Barcellos;Emerson Pereira/Itaqui;Paulo Santos/Paulo Almeida;Antônio Carlos Zago/Tonhão;João Paulo/João Paulo;Mineiro/Luciano Almeida;Mirandinha/Hamilton;Dener/Augusto;Ricardo Oliveira/Zé Roberto;Neymar/Danilo;Alan Santos/Geuvânio;Neymar/Alan Santos;Neymar/Geuvânio;Gílton/Givaldo;Ayupe/Macula;Odvan/André Silva'''.split(';')}
NAO|={(b,a) for a,b in NAO}
CURTO=set('''Neto;Josimar;Edílson;Bene;Bilu;Bilú;Chico;Tony;Ricardinho;Gabigol;Chiquinho;Flávio;Amaral;Edu;Marinho;Boiadeiro;William;Geraldão;Robgol;Renatinho;Ivan Rocha'''.split(';'))
par=collections.defaultdict(set)
for l in log.split('\n'):
    p=l.split(' | ')
    if p[0]=='SUSP' and int(p[1][-4:])<2014 and (p[2],p[6])not in NAO: par[p[1]].add((p[2],p[6]))
i=log.index('duplicados evitados'); j=log.index('posição corrigida')
for l in log[i:j].split('\n')[1:]:
    p=[x.strip() for x in l.split('|')]
    if len(p)>4: par[p[1]+'|'+p[2]].add((p[3],p[5]))
pares={x for s in par.values() for x in s}
for k in d:  # o mesmo par vale para os outros anos do clube
    if int(k[-4:])<2014:
        for k2 in list(par):
            if k2[:-5]==k[:-5] and abs(int(k2[-4:])-int(k[-4:]))<=6: par[k]|={x for x in par[k2]}
for x,cl,y0,y1 in((('Eugênio Souza','Eugênio'),'Cruzeiro',1987,1987),(('Wagner','Wágner'),'Fortaleza',1980,1989),(('Wagner','Wágner'),'Guarani',1980,1989),(('Mauro Cabeção','Mauro'),'Santos',1980,1984),(('Roger Machado','Roger'),'Grêmio',1994,2003),(('Jayme de Almeida','Almeida'),'Guarani',1982,1982)):
    for y in range(y0,y1+1): par[f'{cl}|{y}'].add(x)
n=0;V=set()
for k,s in par.items():
    if k not in d: continue
    for a,b in s:
        A=[x for x in d[k] if x[1]==a];B=[x for x in d[k] if x[1]==b]
        if len(A)!=1 or len(B)!=1 or (A[0][2]=='GOL')!=(B[0][2]=='GOL'): continue
        x,y=A[0],B[0]; fica,sai=sorted((x,y),key=lambda c:(len(c)>7,-c[3]))
        nome=next((t for t in(a,b) if t in CURTO),None)
        if a in('Boiadeiro',) or b in('Boiadeiro',): nome='Boiadeiro' if 'Thiago Xavier' in(a,b) else 'Marco Antônio Boiadeiro'
        if {a,b}&{'Chiquinho Carioca','Chiquinho Carlos'}: nome=None
        fica[1]=nome or max((a,b),key=len); d[k].remove(sai); d[k].sort(key=lambda c:-c[3]); n+=1; V.add(tuple(sorted((a,b)))+(fica[1],))
for x in d['Santos|2013']:
    if x[1]=='Neymar': x[2]='ATA'
menos=[k for k in d if len(d[k])<16]
for k in menos: del d[k]
print('juntados',n,'pares',len(V),'| elencos que caíram de 16:',menos,'| ficaram',len(d),sum(map(len,d.values())))
print(sorted(x[2] for x in V)); print('Santos 2013',[x[1:4] for x in d['Santos|2013'] if x[2]=='ATA'])
json.dump(d,open('/home/user/terrao-fc/elencos.json','w'),ensure_ascii=False,allow_nan=False,separators=(',',':'))
# nome contido no outro, mesma posição: revisar no olho
r=collections.defaultdict(list)
for k,l in d.items():
    for i,x in enumerate(l):
        for y in l[i+1:]:
            a,b=set(N(x[1]).split()),set(N(y[1]).split())
            if (a<b or b<a or N(x[1])==N(y[1])) and x[2]==y[2] and (len(x)>7 or len(y)>7): r[tuple(sorted((x[1],y[1])))].append(k.replace('|',' '))
print(len(r)); [print(a,'/',b,'',v[:3]) for (a,b),v in sorted(r.items())]
