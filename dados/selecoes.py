"""Seleções das Copas de 1950 a 2026 -> selecoes.json. Fontes: Fjelstul World Cup Database (1950-2022), Wikipédia em inglês (2026) e Wikidata."""
import csv,json,re,sys,os,urllib.parse,collections,numpy as np,pandas as pd
sys.path.insert(0,'src'); from fichas import N
PT=dict(x.split(':') for x in '''Algeria:Argélia|Angola:Angola|Argentina:Argentina|Australia:Austrália|Austria:Áustria|Belgium:Bélgica|Bolivia:Bolívia|Bosnia and Herzegovina:Bósnia|Brazil:Brasil|Bulgaria:Bulgária|Cameroon:Camarões|Canada:Canadá|Chile:Chile|China:China|Colombia:Colômbia|Costa Rica:Costa Rica|Croatia:Croácia|Czech Republic:Tchéquia|Czechoslovakia:Tchecoslováquia|Denmark:Dinamarca|East Germany:Alemanha Oriental|Ecuador:Equador|Egypt:Egito|El Salvador:El Salvador|England:Inglaterra|France:França|Germany:Alemanha|Ghana:Gana|Greece:Grécia|Haiti:Haiti|Honduras:Honduras|Hungary:Hungria|Iceland:Islândia|Iran:Irã|Iraq:Iraque|Israel:Israel|Italy:Itália|Ivory Coast:Costa do Marfim|Jamaica:Jamaica|Japan:Japão|Kuwait:Kuwait|Mexico:México|Morocco:Marrocos|Netherlands:Holanda|New Zealand:Nova Zelândia|Nigeria:Nigéria|North Korea:Coreia do Norte|Northern Ireland:Irlanda do Norte|Norway:Noruega|Panama:Panamá|Paraguay:Paraguai|Peru:Peru|Poland:Polônia|Portugal:Portugal|Qatar:Catar|Republic of Ireland:Irlanda|Romania:Romênia|Russia:Rússia|Saudi Arabia:Arábia Saudita|Scotland:Escócia|Senegal:Senegal|Serbia:Sérvia|Serbia and Montenegro:Sérvia e Montenegro|Slovakia:Eslováquia|Slovenia:Eslovênia|South Africa:África do Sul|South Korea:Coreia do Sul|Soviet Union:União Soviética|Spain:Espanha|Sweden:Suécia|Switzerland:Suíça|Togo:Togo|Trinidad and Tobago:Trinidad e Tobago|Tunisia:Tunísia|Turkey:Turquia|Ukraine:Ucrânia|United Arab Emirates:Emirados Árabes|United States:Estados Unidos|Uruguay:Uruguai|Wales:País de Gales|West Germany:Alemanha Ocidental|Yugoslavia:Iugoslávia|Zaire:Zaire|DR Congo:RD Congo|Cape Verde:Cabo Verde|Curaçao:Curaçao|Jordan:Jordânia|Uzbekistan:Uzbequistão'''.split('|'))
PW={'Q193592':'MEI','Q336286':'ZAG','Q280658':'ATA','Q201330':'GOL','Q8025128':'LAT','Q90173132':'MEI'}
FINO={'RB':'LAT','LB':'LAT','LWB':'LAT','RWB':'LAT','CB':'ZAG','SW':'ZAG'}; CR=dict(GK='GOL',DF='DF',MF='MEI',FW='ATA')
le=lambda f:[r for r in csv.DictReader(open(f'wc/{f}.csv')) if "Men's" in r.get('tournament_name',"Men's") and int(r.get('tournament_id','WC-1950')[3:])>=1950]
tit=lambda u:urllib.parse.unquote(u.split('wiki/')[-1]).replace('_',' ') if 'wiki/' in u else None
J={r['player_id']:r for r in csv.DictReader(open('wc/players.csv'))}; na=lambda s:'' if s=='not applicable' else s
L=[dict(sel=r['team_name'],y=int(r['tournament_id'][3:]),pid=int(r['player_id'][2:]),t=tit(J[r['player_id']]['player_wikipedia_link']),nome=(na(r['given_name'])+' '+na(r['family_name'])).strip(),cr=CR[r['position_code']],n=int(r['shirt_number'] or 0),nasc=int(J[r['player_id']]['birth_date'][:4]) if J[r['player_id']]['birth_date'][:4].isdigit() else None) for r in le('squads')]
# 2026
s=json.load(open('sel/sq19.json'))['2026 FIFA World Cup squads']; porT={x['t']:x['pid'] for x in L if x['t']}; nv=200000; sec=None
for lin in s.split('\n'):
    m=re.match(r'===\s*([^=]+?)\s*===\s*$',lin)
    if m: sec=re.sub(r'\[\[(?:[^|\]]*\|)?|\]\]','',m[1])
    m=re.search(r'\{\{\s*(?:nat fs g player|national football squad player|football squad player|nat fs player)',lin,re.I)
    if m and sec:
        a=re.search(r'name\s*=\s*(?:\{\{[Ss]ortname\|([^|}]*)\|([^|}]*)(?:\|([^|}=]*))?[^}]*\}\}|\[\[([^|\]]+)(?:\|([^\]]*))?\]\]|([^|{}\[\]]+))',lin); p=re.search(r'pos\s*=\s*(\w\w)',lin); b=re.search(r'(?:birth date and age2?|bda2?|birth date)\|[^}]*?\b((?:19[78]|199|200|201)\d)\b\|\d+\|\d+\s*[|}]',lin); yb=re.findall(r'\|((?:19[789]|20[01])\d)\|',lin[lin.find('age'):])
        if not a or not p: print('LINHA?',sec,lin[:200]); continue
        nome=(f'{a[1]} {a[2]}' if a[1] is not None else a[5] or a[4] or a[6]).strip(); t=(a[3] or f'{a[1]} {a[2]}').strip() if a[1] is not None else (a[4] or '').strip() or None
        if t in porT: pid=porT[t]
        else: nv+=1; pid=nv
        no=re.search(r'no\s*=\s*(\d+)',lin); cap=re.search(r'caps\s*=\s*(\d+)',lin)
        L.append(dict(sel=sec,y=2026,pid=pid,t=t,nome=re.sub(r'\s*\(.*','',nome),cr=CR[p[1]],n=int(no[1]) if no else 0,nasc=int(yb[0]) if yb else None))
q26=collections.Counter(x['sel'] for x in L if x['y']==2026); print('2026',len(q26),q26); print('sem tradução',{x['sel'] for x in L}-set(PT))
json.dump(sorted({x['t'] for x in L if x['t'] and x['y']==2026}),open('sel/titulos26.json','w'),ensure_ascii=False)
if len(sys.argv)<2: sys.exit()
W=json.load(open('sel/wd.json')); RD=json.load(open('sel/redir.json')) if os.path.exists('sel/redir.json') else {}
# posição fina: por onde jogou nas Copas, senão Wikidata, senão fichas brasileiras
V=collections.defaultdict(collections.Counter); INI=collections.Counter(); JOG=collections.Counter()
for r in le('player_appearances'):
    k=int(r['player_id'][2:]); y=int(r['tournament_id'][3:]); JOG[k,y]+=1; INI[k,y]+=int(r['starter'])
    if r['position_code'] in FINO: V[k][FINO[r['position_code']]]+=1
G=collections.Counter((int(r['player_id'][2:]),int(r['tournament_id'][3:])) for r in le('goals') if r.get('own_goal')=='0')
FB={}
for f in('out/fichas.json','out/fichas_g.json'): FB.update(json.load(open(f)))
EN={k:v for k,v in json.load(open('sel/posen.json')).items() if v} if os.path.exists('sel/posen.json') else {}; AMB=set()
for x in L:
    w=W.get(x['t'] or '') or W.get(RD.get(x['t'],{}).get('alvo')) or {}; x['sl']=w.get('sl') or (30 if x['t']=='Zito (footballer)' else 14)  # sem página achada: fama mediana; Zito, bicampeão, lançado à mão
    x['pt']=w.get('pt'); ps=[PW[p] for p in w.get('pos',[]) if p in PW]
    if x['cr']!='DF': x['pos']=x['cr']; continue
    v=V[x['pid']]; fb=(FB.get(x['pt']) or {}).get('pos')
    en=EN.get(x['t']); x['pos']=v.most_common(1)[0][0] if v else fb if fb in('ZAG','LAT') else en or ('LAT' if 'LAT' in ps else None)
    if not v and fb not in('ZAG','LAT') and en is None and x['t']: AMB.add(x['t'])
json.dump(sorted(AMB),open('sel/amb.json','w'),ensure_ascii=False); print('defensores sem lado',len(AMB)); R=dict(csv_pos=0); FIM={(r['tournament_id'][3:],r['team_name']):r['performance'] for r in le('qualified_teams')}; ST={(r['tournament_id'][3:],r['team_name']):int(r['position']) for r in le('tournament_standings')}
P26=json.load(open('sel/campanha26.json')) if os.path.exists('sel/campanha26.json') else {}
def bonus(sel,y):
    f=P26.get(sel) if y==2026 else {1:'c',2:'v'}.get(ST.get((str(y),sel))) or FIM.get((str(y),sel),'')
    return {'c':4.5,'v':3.5}.get(f) or (3 if re.search('semi|third|final$|final round|^3|^4',f or '') and 'quarter' not in f and 'round of' not in f else 1.5 if 'quarter' in (f or '') else .3 if 'round of 16' in (f or '') or 'second group' in (f or '') else -1)
d=pd.DataFrame(L); d['g']=[G[p,y] for p,y in zip(d.pid,d.y)]; d['ini']=[INI[p,y] if y>=1970 and y<2026 else np.nan for p,y in zip(d.pid,d.y)]
d.loc[d.pos.isna()&(d.cr=='DF'),'pos']='?'
# sem informação: laterais usavam 2, 3, 4 ou 6 conforme o país; completa o que faltar no elenco pelo menos conhecido
for k,g in d[d.cr=='DF'].groupby(['sel','y']):
    tem=(g.pos=='LAT').sum(); q=g[g.pos=='?']; alvo=max(0,min(len(q),round(len(g)*.4)-tem)); i=q.assign(o=q.n.map({2:0,3:1,6:2,4:3}).fillna(9)).sort_values('o').index
    d.loc[i[:alvo],'pos']='LAT'; d.loc[i[alvo:],'pos']='ZAG'
z=lambda s:(s-s.mean())/(s.std() or 1)
d['fama']=np.log1p(d.sl); d['zf']=d.groupby('y').fama.transform(z).clip(-2.2,3); d['zp']=d.groupby('pos').fama.transform(z).clip(-2.2,3)
id_=d.y-d.nasc.fillna(d.y-26); jovem=(22-id_).clip(0)*.3*(d.g<3); velho=(id_-33).clip(0)*.15
d['b']=.55*d.zf+.45*d.zp+.22*d.g.clip(0,6)*d.pos.map(dict(GOL=1,ZAG=1.3,LAT=1.3,MEI=1.1,ATA=.8))+(d.ini.clip(0,5).fillna(2.2)-2.2)*.12-jovem-velho
d['bo']=[bonus(s_,y) for s_,y in zip(d.sel,d.y)]
d['nota']=(70+z(d.b)*7.6+d.bo).clip(50,98).round().astype(int)
def nome(x):
    n=re.sub(r'\s*\(.*','',x.pt).strip() if isinstance(x.pt,str) else x.nome
    if x.sel in('Brazil','Portugal','Angola') and len(x.nome.split())==1: n=x.nome
    return re.sub(r'( (de|da|do|dos|das|del|la|van|der|den))+$','',' '.join(n.split()[:3]),flags=re.I) if len(n)>22 else n
d['nome2']=[nome(x) for x in d.itertuples()]
o={}  # quem não fecha uma formação serve na escolha e não vira adversário
for (s_,y),g in d.groupby(['sel','y']):
    g=g.drop_duplicates('pid'); k=g.pos.value_counts()
    if len(g)<16: print('fora',s_,y,len(g),dict(k)); continue
    o[f'{PT[s_]}|{y}']=[[30000000+int(r.pid),r.nome2,r.pos,int(r.nota)] for r in g.sort_values('nota',ascending=False).itertuples()]
json.dump(o,open('out/selecoes.json','w'),ensure_ascii=False,separators=(',',':')); print(len(o),sum(map(len,o.values())),os.path.getsize('out/selecoes.json'))
top=d.sort_values('nota',ascending=False); print([(r.nome2,PT[r.sel],r.y,r.nota) for r in top.head(60).itertuples()])
for k in('Brasil|1958','Brasil|1970','Brasil|1982','Brasil|2002','Hungria|1954','Argentina|1986','Holanda|1974','França|1998','Argentina|2022','Brasil|2026','Haiti|1974','Espanha|2026','Inglaterra|1966'): print(k,[(x[1],x[2],x[3]) for x in o.get(k,[])])
print(d.groupby('pos').nota.describe().round(1)[['count','mean','min','max']])
