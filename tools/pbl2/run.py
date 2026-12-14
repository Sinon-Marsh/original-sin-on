import json,time,collections
from gen import *
t=time.time();ALL={}
for c in D:
    if c['mc']<=5:continue
    ALL[c['n']]=routes(c['n'])
print('t',time.time()-t)
cnt=[len(v) for v in ALL.values()]
print('cases',len(ALL),'routes',sum(cnt),'min',min(cnt),'max',max(cnt),'zero',[n for n,v in ALL.items() if not v])
print(collections.Counter(v[0][4] for v in ALL.values() if v))
json.dump(ALL,open('routes.json','w'),ensure_ascii=False)
# folder consistency
P=json.load(open('/home/claude/original-sin-on-data/progress.json'))
byid={c['id']:c['n'] for c in D}
for f in P['meta']['folders']:
    if f.get('name','').split('. ')[0].isdigit() and 'Reduce con' in f['name']:
        X=f['name'].split('Reduce con ')[1].split(' (')[0]
        ids=f['ids'];has=sum(any(r[1]==X for r in ALL.get(byid[i],[])) for i in ids)
        best=sum(ALL.get(byid[i]) and ALL[byid[i]][0][4]==min(r[4] for r in ALL[byid[i]] if r[1]==X) if any(r[1]==X for r in ALL.get(byid[i],[])) else 0 for i in ids)
        print(f['name'],len(ids),'tiene ruta',has,'óptima',best)
