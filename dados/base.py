import sys,json,glob,re,os
import pandas as pd
R=sys.argv[1]; OUT=sys.argv[2]
POS={'1':'GOL','2':'LAT','3':'ZAG','4':'MEI','5':'ATA','6':'TEC','gol':'GOL','lat':'LAT','zag':'ZAG','mei':'MEI','ata':'ATA','tec':'TEC'}
rows=[]
def num(d,c): return pd.to_numeric(d[c],errors='coerce').fillna(0) if c in d else pd.Series(0.0,index=d.index)
def add(y,rod,d,pid,nome,clube,pos,pts,jogou):
    o=pd.DataFrame({'ano':y,'rodada':rod,'id':pid,'nome':nome,'clube':clube,'pos':pos,'pontos':pts,'jogou':jogou})
    for s in 'G A SG DE DD'.split(): o[s]=num(d,s)
    rows.append(o)
for y in (2014,2015,2016):
    p=f'{R}/{y}/{y}_'; s=pd.read_csv(p+'scouts_raw.csv',low_memory=False)
    j=pd.read_csv(p+'jogadores.csv'); t=pd.read_csv(p+'times.csv')
    ap='Apelido' if 'Apelido' in j else 'Nome'
    j=j.drop_duplicates('ID').set_index('ID'); t=t.drop_duplicates('ID').set_index('ID')['Nome']
    aid=[c for c in s if c.lower() in('atletaid','atleta')][0]; cid='ClubeID' if 'ClubeID' in s else 'Clube'
    s=s[s.Rodada>0]
    c=pd.to_numeric(s[cid],errors='coerce').fillna(s[aid].map(j.ClubeID))
    pos=s[aid].map(j.PosicaoID)
    add(y,s.Rodada,s,s[aid],s[aid].map(j[ap]),c.map(t),pos,num(s,'Pontos'),num(s,'Participou')>0 if 'Participou' in s else num(s,'Pontos')!=0)
def full(y,rod,d):
    d=d.rename(columns=lambda c:c.replace('athletes.','').replace('atletas.',''))
    pts=num(d,'pontos_num')
    jog=d['entrou_em_campo'].astype(str).str.lower().isin(['true','1','1.0']) if 'entrou_em_campo' in d else pts!=0
    add(y,rod,d,d.atleta_id,d.apelido,d['clube.id.full.name'],d.posicao_id,pts,jog)
d=pd.read_csv(f'{R}/2017/2017_scouts_raw.csv',low_memory=False); full(2017,d.Rodada,d)
for y in range(2018,2027):
    for f in glob.glob(f'{R}/{y}/*'):
        k=int(re.findall(r'\d+',os.path.basename(f))[-1])
        if k==0: continue
        if y==2021:
            m=json.load(open(f,encoding='cp1252')); cl={int(a):b['nome'] for a,b in m['clubes'].items()}
            L=[{**{q:a.get(q) for q in('atleta_id','apelido','posicao_id','pontos_num','entrou_em_campo')},'clube.id.full.name':cl.get(a['clube_id']),**(a.get('scout') or {})} for a in m['atletas']]
            d=pd.DataFrame(L)
            if d.entrou_em_campo.isna().all(): d=d.drop(columns='entrou_em_campo')
            k-=1 # Mercado_N traz o resultado da rodada N-1
        else: d=pd.read_csv(f,low_memory=False)
        full(y,k,d)
b=pd.concat(rows); b['pos']=b.pos.astype(str).str.replace('.0','').map(POS)
b=b[b.jogou&b.clube.notna()].drop_duplicates(['ano','rodada','id'])
b.to_pickle(OUT)
print(b.groupby('ano').agg(linhas=('id','size'),jog=('id','nunique'),clubes=('clube','nunique'),rod=('rodada','nunique'),sempos=('pos',lambda x:x.isna().sum())))
print({y:sorted(g.clube.unique()) for y,g in b.groupby('ano')})
