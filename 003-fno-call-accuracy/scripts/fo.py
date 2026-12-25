"""Shared F&O price helpers: futures panel with corporate-action factors, call timing, expiry choice."""
import pandas as pd,numpy as np,re
IDX={'NIFTY','BANKNIFTY','FINNIFTY','MIDCPNIFTY','NIFTYNXT50'}
f=pd.read_parquet('fo/fut.parquet');f=f[(f.c>0)&(f.settle>0)]
NOTCA={('ADANIENT','2020-08-26'),('DELTACORP','2023-07-12'),('IDEA','2020-06-22'),('IEX','2025-07-24'),('JINDALSTEL','2020-09-22'),('PVR','2020-04-24'),('SRTRANSFIN','2020-04-21'),('ZEEL','2024-01-23')}
f=f.sort_values(['sym','expiry','date'])
p=f.groupby(['sym','expiry']).settle.shift();r=f.o/p
c=f[(f.o>0)&((r<.8)|(r>1.25))].assign(r=r).groupby(['sym','date']).r.median().reset_index()
c=c[[(a,str(b)[:10]) not in NOTCA for a,b in zip(c.sym,c.date)]]
CA={s:list(zip(g.date,g.r)) for s,g in c.groupby('sym')}
def fac(s,a,b):
    """product of price factors for corporate actions after a, up to b"""
    k=1.
    for d,r in CA.get(s,[]):
        if a<d<=b:k*=r
    return k
f['o']=np.where(f.o>0,f.o,f.c)
F={s:g for s,g in f.groupby('sym')}
FX={(s,e):g.set_index('date') for (s,e),g in f.groupby(['sym','expiry'])}
DAYS=pd.DatetimeIndex(sorted(f.date.unique()))
ONDAY={d:g for d,g in f.groupby('date')}
def entry(ist):
    """(date, 'o' or 'c'): before 09:15 that day's open, in market hours that day's close, later the next open"""
    d=ist.normalize();t=ist.hour*60+ist.minute;i=DAYS.searchsorted(d)
    if i>=len(DAYS): return None
    if DAYS[i]==d:
        if t<555: return d,'o'
        if t<930: return d,'c'
        i+=1
        if i>=len(DAYS): return None
    return DAYS[i],'o'
def near(front,hd):
    return front[front.expiry>=hd].sort_values('expiry')
