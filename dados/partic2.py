import sys,os,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fichas import N,limpa; from cobertura import AL
D=json.load(open('out/edicoes.json'))
def clubes(s):
    r=[]
    for m in re.finditer(r'\{\{\s*futebol\s+([^|}]+)|\[\[([^\]|]+)(?:\|([^\]]*))?\]\]',s,re.I):
        for x in m.groups():
            if x and AL.get(N(x)): 
                if AL[N(x)] not in r: r.append(AL[N(x)])
                break
    return r
if __name__=="__main__":
  for a in range(1980,2003):
      for k in D:
          if str(a) not in k and not(a==2000 and 'João Hav' in k): continue
          s=limpa(D[k]); h=[(m.start(),len(m[1]),m[2].strip()) for m in re.finditer(r'^(=+)\s*(.*?)\s*=+\s*$',s,re.M)]+[(len(s),1,'')]
          print('##',a,' | '.join(f"{t}:{len(clubes(s[p:h[i+1][0]]))}" for i,(p,n,t) in enumerate(h[:-1]) if len(clubes(s[p:h[i+1][0]]))>=6))
