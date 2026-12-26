import json,re,collections,sys
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from fichas import N
AL={}
for nome,l in {'Flamengo':'flamengo|cr flamengo','Vasco':'vasco|vasco da gama','Botafogo':'botafogo|botafogo rj|botafogo fr','Fluminense':'fluminense|fluminense rj','América-RJ':'america rj|america','Bangu':'bangu','Corinthians':'corinthians|corinthians sp','Palmeiras':'palmeiras','São Paulo':'sao paulo|sao paulo fc','Santos':'santos|santos fc','Portuguesa':'portuguesa|portuguesa sp|portuguesa de desportos','Guarani':'guarani|guarani sp','Ponte Preta':'ponte preta','Bragantino':'bragantino|red bull bragantino|bragantino sp','Cruzeiro':'cruzeiro','Atlético-MG':'atletico mineiro|atletico mg','América-MG':'america mineiro|america mg','Grêmio':'gremio','Internacional':'internacional|internacional rs|inter','Juventude':'juventude','Coritiba':'coritiba','Athletico-PR':'atletico pr|athletico pr|atletico paranaense|athletico paranaense','Paraná':'parana|parana clube','Bahia':'bahia','Vitória':'vitoria|vitoria ba','Sport':'sport|sport recife|sport do recife','Náutico':'nautico','Santa Cruz':'santa cruz|santa cruz pe','Goiás':'goias','Criciúma':'criciuma','Ceará':'ceara','Fortaleza':'fortaleza','Figueirense':'figueirense','São Caetano':'sao caetano','Gama':'gama','Remo':'remo','Paysandu':'paysandu','Inter de Limeira':'inter de limeira|internacional sp|internacional de limeira','União São João':'uniao sao joao'}.items():
    for a in l.split('|'): AL[a]=nome
if __name__=='__main__':
    F=json.load(open(sys.argv[2])); C=collections.defaultdict(collections.Counter); r=collections.Counter()
    for t,f in F.items():
        for c,a,b,j,g in f['p']:
            k=AL.get(N(c))
            if not k: r[c]+=1; continue
            for y in range(max(a,1980),min(b,2002)+1): C[k][y]+=1
    print('clube',*range(1980,2003,2))
    for k in C: print(k,*[C[k][y] for y in range(1980,2003,2)])
    print(r.most_common(40))
