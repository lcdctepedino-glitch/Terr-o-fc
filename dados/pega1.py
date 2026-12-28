import sys,json; sys.argv=['x']; src=open('src/wpv.py').read().split('\nA=[')[0]; exec(src)
r=paginas(['2026 FIFA World Cup','2026 FIFA World Cup knockout stage']); json.dump(r,open('sel/copa26.json','w'),ensure_ascii=False); print({k:len(v) for k,v in r.items()})
