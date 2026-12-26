"""Lista os jogos do Footballia por competição, um pedido a cada 3 s (robots.txt permite)."""
import re,html,json,subprocess,time,sys,os
O='fb/lista.json'; L=json.load(open(O)) if os.path.exists(O) else {}
def pega(u):
    for i in range(4):
        r=subprocess.run(['curl','-s','-L','-m','40','-A','football-squads-research/0.1 (generic script)','-w','\n%{http_code}','https://footballia.eu'+u],capture_output=True,text=True,errors='replace').stdout
        b,_,c=r.rpartition('\n'); time.sleep(3)
        if c=='200': return b
        print(u,c,flush=True)
        if c in('403','429'): time.sleep(60)
        if c=='404': return ''
    sys.exit('site recusou; parando')
if __name__=='__main__':
  for c in sys.argv[1:]:
      p=n=1
      while p<=n:
          k=f'{c}?{p}'
          if k not in L:
              s=pega(f'/competitions/{c}?page={p}'); q=[int(x) for x in re.findall(r'\?page=(\d+)',s)]; R=[]
              for tr in re.findall(r'<tr>(.*?)</tr>',s[s.find('id="matches"'):s.find('id="goals"') if 'id="goals"' in s else None],re.S):
                  m=re.search(r'href="(/matches/[^"]+)"',tr)
                  if m: R.append([m[1],*[html.unescape(re.sub('<[^>]+>','',x)).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)],[html.unescape(x) for x in re.findall(r'itemprop="name">([^<]+)',tr)][:2]])
              L[k]=dict(n=max(q+[p]),r=R); json.dump(L,open(O,'w'),ensure_ascii=False)
          n=max(n,L[k]['n']) ; p+=1
      print(c,n,'páginas',sum(len(v['r']) for k,v in L.items() if k.startswith(c+'?')),'jogos',flush=True)
  print('FIM')
