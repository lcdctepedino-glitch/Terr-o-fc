"""elencos_2014_2026.csv -> elencos.json. Nota = posição do jogador entre os da mesma função e ano."""
import sys,json,pandas as pd
e=pd.read_csv(sys.argv[1]); e=e[(e.jogos>=5)&e.nome.notna()].copy()
g=e.groupby(['ano','pos']).media
e['m']=(e.media*e.jogos+g.transform('mean')*8)/(e.jogos+8)   # poucos jogos puxam para a média
z=e.groupby(['ano','pos']).m.transform(lambda s:(s-s.mean())/s.std())
e['nota']=(70+z*7.5).clip(50,97).round().astype(int)
out={}
for (a,c),q in e.groupby(['ano','clube']):
    out[f'{c}|{a}']=[[int(r.id),r.nome.strip(),r.pos,int(r.nota),int(r.jogos),None if a==2020 else int(r.gols),None if a==2020 else int(r.assist)] for r in q.sort_values('nota',ascending=False).itertuples()]
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
print(len(out),sum(map(len,out.values())))
print(e.groupby('pos').nota.describe().round(1))
for a in(2015,2019,2020,2024): print(a,[tuple(x) for x in e[e.ano==a].nlargest(9,'nota')[['nome','clube','pos','nota']].values])
