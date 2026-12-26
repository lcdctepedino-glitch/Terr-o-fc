"""Baixa as escalações dos jogos que envolvem times incompletos. Uso: fbjogos.py [so_conta]"""
import re,html,json,sys,os,time,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fichas import N
MAPA={'Goiás':'goias','Náutico':'nautico|nautico capibaribe','Paysandu':'paysandu','Santa Cruz':'santa cruz','Ceará':'ceara','Vitória':'vitoria','Fortaleza':'fortaleza','Sport':'sport recife|sport do recife|sport','Bahia':'bahia','Athletico-PR':'atletico paranaense|athletico paranaense|athletico pr|atletico pr','Criciúma':'criciuma','Inter de Limeira':'inter limeira|inter de limeira|internacional limeira|internacional de limeira','Portuguesa':'portuguesa|portuguesa de desportos|portuguesa desportos','Bragantino':'bragantino|red bull bragantino','Remo':'remo|clube do remo','Bangu':'bangu','Paraná':'parana|parana clube','União São João':'uniao sao joao|uniao sao joao araras','Gama':'gama','Coritiba':'coritiba','Ponte Preta':'ponte preta','Juventude':'juventude','América-MG':'america mineiro|america mg','América-RJ':'america rj|america rio|america','Guarani':'guarani','Cruzeiro':'cruzeiro','Internacional':'internacional','Atlético-MG':'atletico mineiro|atletico mg','Palmeiras':'palmeiras','Botafogo':'botafogo|botafogo rj','Vasco':'vasco|vasco da gama','Atlético-GO':'atletico goianiense|atletico go','Fluminense':'fluminense','Corinthians':'corinthians','Figueirense':'figueirense','Avaí':'avai','Santo André':'santo andre','Santos':'santos','Flamengo':'flamengo','Grêmio':'gremio|gremio fbpa','São Paulo':'sao paulo','São Caetano':'sao caetano','Ipatinga':'ipatinga'}
R={a:c for c,l in MAPA.items() for a in l.split('|')}
def clube(n):
    a=' '.join(w for w in N(n).split() if w not in('fc','ec','sc','ac','fr','cr','ca','aa','se','esporte','clube','futebol','cf','rs','ad','a','e','c','f','s'))
    return R.get(a) or R.get(N(n))
def alvos():
    d=json.load(open('/home/user/terrao-fc/elencos.json')); r=json.load(open('out/relatorio.json')); M=dict(GOL=2,ZAG=3,LAT=3,MEI=4,ATA=3); A={(c,a):0 for c,a,_ in r['fora']}
    for k,l in d.items():
        c,a=k.split('|'); n=collections.Counter(x[2] for x in l)
        if 1980<=int(a)<=2012 and (len(l)<18 or any(n[p]<m for p,m in M.items())): A[c,int(a)]=len(l)
    return A
def escolhe():
    L=json.load(open('fb/lista.json')); A=alvos(); J=collections.defaultdict(list); sem=collections.Counter()
    for k,v in L.items():
        for u,data,_,comp,fase,temp,t in v['r']:
            m=re.search(r'(19|20)\d\d',temp or data)
            if not m or not 1980<=int(m[0])<=2012: continue
            for x in t:
                c=clube(x)
                if not c: sem[x]+=1
                elif (c,int(m[0])) in A: J[c,int(m[0])].append((not k.startswith('campeonato-brasileiro?'),u))
    S={}
    for q,l in J.items():
        l=sorted(set(l)); n=8; esc=[l[int(i*len(l)/n)] for i in range(n)] if len(l)>n else l   # espalhados pela temporada
        for _,u in esc: S[u]=1
    return A,J,list(S),sem
def escalacao(s):
    b=s[s.find('class="players"'):]; E=[]
    for sec in('starters','reserves'):
        i0=b.find(f'<tr class="{sec}"')
        if i0<0: continue
        f=min([x for x in(b.find(f'<tr class="{o}"',i0+5) for o in('coaches','reserves','comments')) if x>0] or [len(b)])
        col=re.split(r'<td [^>]*width="45%"',b[i0:f])[1:]
        for lado,x in enumerate(col[:2]):
            for o,p in enumerate(re.findall(r'<tr class="player".*?</tr>',x,re.S)):
                m=re.search(r'href="/players/([^"]+)" title="([^"]*)".*?name">([^<]*)',p,re.S); num=re.search(r'team_number"[^>]*>(\d+)',p); ida=re.search(r'class="age"[^>]*>(\d+)',p)
                if m: E.append([lado,sec[0],o,int(num[1]) if num else None,m[1],html.unescape(m[2]),html.unescape(m[3]),int(ida[1]) if ida else None])
    return E
if __name__=='__main__':
    A,J,S,sem=escolhe(); ja=json.load(open('fb/jogos.json')) if os.path.exists('fb/jogos.json') else {}
    f=[a for a in A if a not in J]; print('alvos',len(A),'com jogos',len(J),'páginas',len(S),'| sem jogo:',len(f)); print('sem jogo e fora do jogo hoje:',[f'{c} {a}' for c,a in f if A[c,a]==0]); print('nomes não mapeados',sem.most_common(40),flush=True)
    if len(sys.argv)>1: sys.exit()
    from fblista2 import pega
    for i,u in enumerate(S):
        if u in ja: continue
        E=escalacao(pega(u))
        ja[u]=E
        if i%10==0 or i==len(S)-1: json.dump(ja,open('fb/jogos.json','w'),ensure_ascii=False); print(i+1,len(S),len(E),flush=True)
    json.dump(ja,open('fb/jogos.json','w'),ensure_ascii=False); print('FIM')
