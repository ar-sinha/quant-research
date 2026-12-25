"""Slice option prices needed for scoring: all index options, and stock options on entry/expiry dates of the calls."""
import sys;sys.path.insert(0,'scripts')
from fo import *
import glob
x=pd.read_csv('calls.csv',parse_dates=['ist']);E={entry(t)[0] for t in x.ist if entry(t)}
A=[];B=[]
for fn in sorted(glob.glob('fo/fo_20*.parquet')):
    o=pd.read_parquet(fn,filters=[('ins','==','OPT')],columns=['date','sym','expiry','strike','typ','o','c','vol','und']);o['sym']=o.sym.astype(str);o['typ']=o.typ.astype(str).str[0]
    A.append(o[o.sym.isin(['NIFTY','BANKNIFTY'])&((o.expiry-o.date).dt.days<=40)|o.sym.isin(['FINNIFTY','MIDCPNIFTY','NIFTYNXT50'])&o.date.isin(E)]);B.append(o[~o.sym.isin(IDX)&o.date.isin(E)&((o.expiry-o.date).dt.days<=70)])
pd.concat(A).to_parquet('fo/optidx.parquet',index=False);pd.concat(B).to_parquet('fo/optstk.parquet',index=False);print(sum(map(len,A)),sum(map(len,B)),len(E))
