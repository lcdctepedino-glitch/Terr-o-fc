"""Elencos sul-americanos que jogaram a Libertadores (2002-2025) -> continente.json. Notas estimadas."""
import sys,json,re,pandas as pd
perf,prof,saida=sys.argv[1:]
p=pd.read_csv(perf,low_memory=False); p=p[p.nb_on_pitch>0].copy(); p['season_name']=p.season_name.astype(str)
l=p[p.competition_id=='CLI']; camp=l.groupby(['team_id','season_name']).nb_on_pitch.max(); n=l.groupby(['team_id','season_name']).player_id.nunique()
ok=n[n>=9].index; ok=[k for k in ok if re.fullmatch(r'20\d\d',k[1])]
q=p.set_index(['team_id','season_name']).loc[lambda d:d.index.isin(ok)].reset_index()
q=q.groupby(['team_id','team_name','season_name','player_id'])[['nb_on_pitch','goals','assists']].sum().reset_index().rename(columns={'nb_on_pitch':'j'})
pr=pd.read_csv(prof,low_memory=False).drop_duplicates('player_id').set_index('player_id')
q['nome']=q.player_id.map(pr.player_name).astype(str).str.replace(r'\s*\(\d+\)$','',regex=True)
def pos(s):
    s=str(s)
    return 'GOL' if 'Goalkeeper' in s else ('ZAG' if 'Centre' in s else 'LAT') if 'Back' in s else 'MEI' if s.startswith('Midfield') else 'ATA' if s.startswith('Attack') else None
q['pos']=q.player_id.map(pr.position).map(pos); q=q[q.pos.notna()&(q.j>=5)&q.nome.notna()&(q.nome!='nan')]
BR='Palmeiras|Grêmio|Corinthians|Internacional$|Flamengo|Mineiro|Santos FC|São Paulo|Cruzeiro|Fluminense|Paranaense|Botafogo|Fortaleza|Chapecoense|Vasco|Bragantino|América Futebol|Coritiba|Goiás|Paraná|Bahia|Caetano|Paysandu|Santo André|Paulista|Sport Club do Recife'
MX='Guadalajara|CF América|Morelia|Toluca|Tigres|Pachuca|UNAM|Cruz Azul|Monterrey|San Luis|Santos Laguna|Necaxa|León|Tijuana|Puebla|Jaguares|Atlante|Santos L'
q=q[~q.team_name.str.contains(BR+'|'+MX)]
def curto(t):
    t=re.sub(r'\s*\(.*?\)','',t)
    for a,b in(("Newell's","Newell's Old Boys"),('Godoy','Godoy Cruz'),('Talleres','Talleres'),('Estudiantes de La','Estudiantes'),('San Lorenzo','San Lorenzo'),('Independiente del Valle','Independiente del Valle'),('LDU','LDU Quito'),('Liga Dep','LDU Quito')):
        if a in t: return b
    return re.sub(r'^(CA|CD|CSD|CS|CR|AA|CF|SC|FC|Club Atlético|Club Social y Deportivo|Club Deportivo|Club|CSyD)\s+|\s+(FC|SA|CF|SAD)$','',t).strip()
mm=q.groupby('pos')[['goals','assists','j']].sum()
for s,k in(('goals','g'),('assists','a')): q[k]=(q[s]+8*q.pos.map(mm[s]/mm.j))/(q.j+8)
q['pj']=q.j/q.groupby(['team_id','season_name']).j.transform('max')
W={'GOL':(1,0,0),'ZAG':(1,.3,.1),'LAT':(1,.3,.5),'MEI':(.7,.8,.6),'ATA':(.5,1.2,.4)}
z=lambda s:((s-s.groupby(q.pos).transform('mean'))/s.groupby(q.pos).transform('std')).fillna(0)
Z={k:z(q[k]) for k in('pj','g','a')}; q['b']=sum(q.pos.map(lambda x,i=i:W[x][i])*Z[k] for i,k in enumerate(('pj','g','a')))
c=pd.Series([camp[(t,s)] for t,s in zip(q.team_id,q.season_name)],index=q.index)
q['nota']=(71+z(q.b)*6.5+(c.clip(4,14)-6)*.8).clip(50,97).round().astype(int)   # quem foi longe na copa ganha bônus
d={}
for (t,s),x in q.groupby(['team_name','season_name']):
    k=x.pos.value_counts()
    if k.get('GOL',0)<1 or k.get('ZAG',0)<2 or k.get('LAT',0)<2 or k.get('MEI',0)<3 or k.get('ATA',0)<2: continue
    d[f'{curto(t)}|{s}']=[[int(r.player_id)+10**7,r.nome,r.pos,int(r.nota),int(r.j),int(r.goals),int(r.assists)] for r in x.sort_values('nota',ascending=False).itertuples()]
json.dump(d,open(saida,'w'),ensure_ascii=False,allow_nan=False,separators=(',',':'))
print(len(d),sum(map(len,d.values()))); print(sorted({k.split('|')[0] for k in d}))
for k in('Boca Juniors|2007','River Plate|2018','Atlético Nacional|2016','Independiente del Valle|2016'): print(k,[x[1:5] for x in d.get(k,[])][:12])
