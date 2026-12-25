import sys;sys.path.insert(0,'scripts')
from fo import *
x=pd.read_csv('calls.csv',parse_dates=['ist']);x=x[x.strikes.notna()]
R=[]
for r in x.itertuples():
    e=entry(r.ist)
    if not e or e[0] not in ONDAY: continue
    g=ONDAY[e[0]];g=g[g.sym.isin(r.sym.split('|'))].sort_values('expiry')
    if not len(g): continue
    S=g[e[1]].iloc[0];k=sorted({float(a[:-1]) for a in r.strikes.split(';')})
    R.append((r.house[:12],r.struct,r.sym,str(e[0])[:10],S,r.strikes,*[round(a/S-1,3) for a in k][:2]))
d=pd.DataFrame(R,columns='house st sym date S k m1 m2'.split());d['idx']=d.sym.isin(IDX)
print(d[(d.m1.abs()>.12)].to_string());d=d[d.m1.abs()<.15];print(d.groupby(['idx','st','house'])[['m1','m2']].agg(['median','count']).round(3).to_string())
print(d[d.idx].to_string())
