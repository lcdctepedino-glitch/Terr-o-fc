"""Campeões por ano (Brasileirão com Taça Brasil e Robertão, Copa do Brasil, Libertadores), das listas da Wikipédia em inglês. Diz o que existe na base."""
import re,json,collections,os
B=json.load(open('/home/user/terr-o-fc/elencos.json')); L=collections.defaultdict(lambda:collections.defaultdict(list))
A={'Atlético Mineiro':'Atlético-MG','Clube Atlético Mineiro':'Atlético-MG','Athletico Paranaense':'Athletico-PR','Atlético Paranaense':'Athletico-PR','Vasco da Gama':'Vasco','Vasco da Gama':'Vasco','Sport Recife':'Sport','Sport do Recife':'Sport','Santo André':'Santo André'}
nome=lambda s:(lambda n:A.get(n,n))(re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\].*',r'\1',s,flags=re.S).strip())
s=open('camp/en-List of Brazilian football champions.txt').read(); s=s[:s.index('==Performances==')]
for m in re.finditer(r'\[\[(\d{4}) [^\]|]*\|[^\]]*\]\][^\n]*?\{\{flagicon\|[^}]*\}\}\s*(\[\[[^\]]*\]\])',s,re.I): L[nome(m[2])][int(m[1])].append('Brasileirão')
s=open('camp/en-Copa do Brasil.txt').read()
for m in re.finditer(r'\n\| \[\[(\d{4}) Copa do Brasil\|\d+\]\]\n[^\n]*?(\[\[[^\]]*\]\])',s): L[nome(m[2])][int(m[1])].append('Copa do Brasil')
s=open('camp/en-List of Copa Libertadores finals.txt').read(); s=s[s.index('==List of finals'):s.index('==Performances')]
for m in re.finditer(r'\n!scope=[^\n]*\[\[(\d{4}) Copa Libertadores\|\d+\]\]\n\|[^\n]*fba\|(\w+)[^\n]*\n\|[^\n\[]*(\[\[[^\]]*\]\])',s):
    if m[2]=='BRA': L[nome(m[3])][int(m[1])].append('Libertadores')
c=collections.Counter(t for x in L.values() for l in x.values() for t in l); print(c); an=collections.defaultdict(set)
for k,x in L.items():
    for y,l in x.items():
        for t in l: an[t].add(y)
print({t:sorted(set(range(min(v),2027))-v) for t,v in an.items()})
fora=[(k,y,l) for k,x in sorted(L.items()) for y,l in sorted(x.items()) if f'{k}|{y}' not in B]; print('FORA DA BASE',len(fora),fora)
print('na base',sum(len(x) for x in L.values())-len(fora)); T='|'.join(k+' '+' '.join(map(str,sorted(x))) for k,x in sorted(L.items())); print(T)
