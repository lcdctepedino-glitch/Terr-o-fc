"""Fichas da Wikipédia (en) no mesmo formato de fichas.py."""
import sys,json,glob,re,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fichas import limpa,campo1,texto,anos,jg,N
from fbjogos import clube
def pos(s):
    s=N(texto(s)); c=[(m.start(),p) for p,r in dict(GOL='goalkeeper',ZAG='cent(?:re|er|ral) ?back|central defender|defender|sweeper|stopper',LAT='(?:left|right|full|wing) ?back|fullback',MEI='midfielder|playmaker',ATA='forward|striker|winger|attacker').items() for m in [re.search(r,s)] if m]
    return min(c)[1] if c else None
def cl(x):
    x=re.sub(r'\(loan\)','',texto(x)).strip(' →'); n=N(x); 
    # "América" e "Atlético" sozinhos são ambíguos; "Vitória" em Portugal vem como "Vitória Guimarães"
    if n in('america','atletico','portuguesa rj','botafogo sp'): return None
    return clube(x)
def ficha(t,s):
    s=limpa(s); m=re.search(r'\{\{\s*infobox football',s,re.I)
    if not m: return None
    f=campo1(s,m.end()); g=lambda k:f.get(k,''); P=[]
    for i in range(1,40):
        lk=re.search(r'\[\[([^|\]]+)',g(f'clubs{i}')); c=cl(g(f'clubs{i}'))
        # quando o nome curto engana, o destino do link decide
        if lk and re.search(r'Botafogo Futebol|\(RN\)|\(Paraná\)|Bolivia|Portugal|Guimarães|Setúbal|Funchal|Santos Laguna|Independiente',lk[1]): c=None
        if lk and 'América Futebol Clube (MG)' in lk[1]: c='América-MG'
        if lk and 'America Football Club (Rio' in lk[1]: c='América-RJ'
        if lk and lk[1]=='Clube Atlético Mineiro': c='Atlético-MG'
        a=anos(texto(g(f'years{i}')))
        if c and a:
            j=jg(g(f'caps{i}'))[0]; q=re.search(r'\d+',g(f'goals{i}')); P.append([c,*a,j,int(q[0]) if q else None])
    b=re.search(r'(?:19|20)\d\d',g('birth_date')); caps=0
    for i in range(1,9):
        x=texto(g(f'nationalteam{i}'))
        if x and not re.search(r'U-?\d\d|under|olympic|futsal|beach',x,re.I): caps=max(caps,jg(g(f'nationalcaps{i}'))[0] or 0)
    return dict(caps=caps,tam=len(s),nome=texto(g('name')) or re.sub(r' \(.*','',t),compl=texto(g('full_name') or g('fullname')),nasc=int(b[0]) if b else None,pos=pos(g('position')),p=P)
if __name__=='__main__':
    R={}
    for a in glob.glob('wpe/p*.json'):
        for t,s in json.load(open(a)).items():
            f=ficha(t,s)
            if f and f['p']: R[t]=f
    json.dump(R,open('out/fichas_en.json','w'),ensure_ascii=False); print(len(R),'sem posição',sum(not f['pos'] for f in R.values()),collections.Counter(f['pos'] for f in R.values()))
    from junta import junta
    P,E=junta('out/fichas.json','wd','wp/membros.json','data/ipz/site/data/packs/br/index.json')
    tem=collections.defaultdict(set)
    for (c,y),v in E.items():
        for t in v: tem[c,y]|={N(P[t]['nome']),N(re.sub(r' \(.*','',t))}
    novo=collections.Counter()
    for t,f in R.items():
        for c,a,b,j,g in f['p']:
            for y in range(max(a,1980),min(b,2002)+1):
                if f['nasc'] and 16<=y-f['nasc']<=43 and N(f['nome']) not in tem[c,y] and N(re.sub(r' \(.*','',t)) not in tem[c,y]: novo[c,y]+=1
    r=json.load(open('out/relatorio.json')); print('novos',sum(novo.values()),'| fora hoje:',[(c,y,n,'+%d'%novo[c,y]) for c,y,n in r['fora'] if novo[c,y]])
