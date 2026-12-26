import sys,pandas as pd
b=pd.read_pickle(sys.argv[1]); OUT=sys.argv[2]
ID={'263':'Botafogo','264':'Corinthians','265':'Bahia','266':'Fluminense','267':'Vasco','275':'Palmeiras','276':'São Paulo','280':'Bragantino','282':'Atlético-MG','284':'Grêmio','285':'Internacional','290':'Goiás','292':'Sport','293':'Athletico-PR','354':'Ceará','356':'Fortaleza','373':'Atlético-GO','262':'Flamengo','277':'Santos','294':'Coritiba'}
AB=dict(BAH='Bahia',BOT='Botafogo',CAM='Atlético-MG',CEA='Ceará',COR='Corinthians',CRU='Cruzeiro',FLA='Flamengo',FLU='Fluminense',FOR='Fortaleza',GRE='Grêmio',INT='Internacional',JUV='Juventude',MIR='Mirassol',PAL='Palmeiras',RBB='Bragantino',SAN='Santos',SAO='São Paulo',SPT='Sport',VAS='Vasco',VIT='Vitória',CAP='Athletico-PR',CFC='Coritiba',CHA='Chapecoense',REM='Remo')
NM={'atlético-mg':'Atlético-MG','são paulo':'São Paulo','Atlético-PR':'Athletico-PR','Athlético-PR':'Athletico-PR'}
def cl(c):
    c=ID.get(c) or AB.get(c) or c
    if c.islower(): c='-'.join(p.upper() if len(p)==2 else p.title() for p in c.split('-'))
    return NM.get(c,c)
b['clube']=b.clube.astype(str).map(cl)
for y in(2014,2015,2016):
    q=b[b.ano==y].groupby('nome').G; print(y,'soma',q.sum().nlargest(3).to_dict(),'max',q.max().max())
b=b.sort_values(['ano','id','rodada'])
for s in('G','A'): # 2015 e 2017+: os scouts são acumulados na temporada
    d=b.groupby(['ano','id'])[s].diff().fillna(b[s]).clip(lower=0)
    b[s]=b[s].where(b.ano.isin([2014,2016]),d)
e=b.groupby(['ano','clube','id']).agg(nome=('nome','last'),pos=('pos','last'),jogos=('rodada','size'),media=('pontos','mean'),gols=('G','sum'),assist=('A','sum')).reset_index()
e=e[e.pos!='TEC'].round({'media':2}); e[['gols','assist']]=e[['gols','assist']].astype(int)
e.to_csv(OUT,index=False)
u=e[e.jogos>=5]; n=u.groupby(['ano','clube']).size()
print('clube-ano',len(n),'cartas(>=5 jogos)',len(u),'min elenco',n.min(),'| clubes/ano',e.groupby('ano').clube.nunique().to_dict())
g=u.groupby(['ano','clube']).pos.value_counts().unstack(fill_value=0); print('sem goleiro/zagueiro x2/lateral x2:',((g.GOL<1)|(g.ZAG<2)|(g.LAT<2)).sum()); print(g.min().to_dict())
print(e[(e.ano==2019)&(e.clube=='Flamengo')].nlargest(16,'jogos').to_string(index=False))
