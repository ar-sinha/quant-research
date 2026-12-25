"""Build a split-adjusted daily price panel from NSE full bhavcopy files.
usage: 02_build_prices.py CSVDIR OUTDIR REFDIR
Adjustment: an overnight open/previous-close ratio far from 1 that sits near a split or bonus ratio is treated as a corporate action."""
import sys,glob,os,datetime as dt,numpy as np,pandas as pd,concurrent.futures as cf
src,out,ref=sys.argv[1:4]
def rd(f):
    d=dt.datetime.strptime(os.path.basename(f)[9:20],'%d-%b-%Y')
    try:x=pd.read_csv(f,skipinitialspace=True,encoding='utf-8-sig')
    except Exception as e:return ('bad',f)
    x.columns=[c.strip() for c in x.columns]
    if 'SERIES' not in x: return ('bad',f)
    x['date']=pd.to_datetime(x.DATE1.str.strip(),format='%d-%b-%Y',errors='coerce')
    mis=(x.date!=d).mean()
    if mis>0: return ('misdated',f)
    x=x[x.SERIES.str.strip().isin(['EQ','BE','BZ','SM','ST'])]
    r=pd.DataFrame({'sym':x.SYMBOL.str.strip(),'date':x.date,'ser':x.SERIES.str.strip()})
    for a,b in [('pc','PREV_CLOSE'),('o','OPEN_PRICE'),('h','HIGH_PRICE'),('l','LOW_PRICE'),('c','CLOSE_PRICE'),('to','TURNOVER_LACS')]: r[a]=pd.to_numeric(x[b],errors='coerce')
    return ('ok',r)
fs=glob.glob(src+'/delivery_*.csv')
with cf.ProcessPoolExecutor(4) as ex: R=list(ex.map(rd,fs,chunksize=20))
bad=[(s,os.path.basename(f)) for s,f in R if s!='ok']
print('files',len(fs),'bad',sum(b[0]=='bad' for b in bad),'misdated',sum(b[0]=='misdated' for b in bad),[b[1] for b in bad if b[0]=='bad'])
p=pd.concat([r for s,r in R if s=='ok']).sort_values(['sym','date','to']).drop_duplicates(['sym','date'],keep='last').reset_index(drop=True)
print(p.shape,p.date.min(),p.date.max(),'trading days',p.date.nunique(),p.sym.nunique())
D=pd.Series(sorted(p.date.unique()));g=D.diff().dt.days;print('gaps>4d',[(str(D[i])[:10],int(g[i])) for i in g.index if g[i]>4])
# corporate actions
prev=p.groupby('sym').c.shift();p['pc']=p.pc.fillna(prev)
rat=p.o/p.pc
# common split and bonus ratios only; rare ones such as 5/7 mislabel 2/3 bonuses on up days
F=np.array(sorted({1/2,1/3,1/4,1/5,1/6,1/10,1/20,1/50,1/100,2/3,3/4,3/5,2/5,1/2.5,2,5,10}))
near=F[np.abs(np.log(rat.fillna(1).to_numpy()[:,None])-np.log(F)[None,:]).argmin(1)]
err=np.abs(np.log(rat/near))
hit=((rat<.79)|(rat>1.7))&(err<.12)
first=p.groupby('sym').cumcount()==0
hit&=~first
p['f']=np.where(hit,near,1.0)
# Demergers, special dividends and rights: use the actual overnight ratio. Small bonuses under the threshold: use the known ratio.
ACT=['TATAMOTORS 2025-10-14','RAYMOND 2024-07-11','ALLCARGO 2023-04-18','NMDC 2022-10-27','STLTECH 2025-04-24','SANOFI 2024-06-13','TVTODAY 2023-02-13','ASTERDM 2024-04-23','M&MFIN 2020-07-22','MOTHERSUMI 2022-01-14','BEML 2022-09-08','TRIVENI 2026-07-22','EDELWEISS 2023-06-02','MAJESCO 2020-12-23','RELIANCE 2023-07-20','ITC 2025-01-06','AARTIIND 2022-10-19','JUBILANT 2021-02-04','SIEMENS 2025-04-07','PEL 2022-08-30','QUESS 2025-04-15','ABFRL 2025-05-22','CUB 2026-06-12','BRIGADE 2026-06-17','NIITLTD 2023-06-08','SKFINDIA 2025-10-15','STAR 2024-12-06','TATACHEM 2020-03-04','VEDL 2026-04-30','ALLCARGO 2025-11-12']
FIX={'PFC 2023-09-21':.8,'BERGEPAINT 2023-09-22':5/6,'CONCOR 2025-07-04':.8,'SONATSOFTW 2022-09-08':.75,'ASTRAL 2021-03-18':.75,'RATNAMANI 2022-06-30':2/3,'VBL 2021-06-10':2/3}
key=p.sym+' '+p.date.astype(str)
for k in ACT:
    i=key==k
    print('actual',k,rat[i].round(3).tolist(),'was',p.f[i].round(3).tolist());p.loc[i,'f']=rat[i]
for k,v in FIX.items(): p.loc[key==k,'f']=v

ca=p[(hit|(rat<.79)|(rat>1.7))&~first].assign(ratio=rat,err=err,applied=hit)
ca.to_csv(out+'/corporate_action_candidates.csv',index=False);print('candidates',len(ca),'applied',hit.sum())
# cumulative factor of all actions strictly after each date
# join a renamed company's old and new symbols into one series (id)
sc=pd.read_csv(ref+'/symbolchange.csv',encoding='latin1');sc.columns=['n','old','new','d']
rg=p.groupby('sym').date.agg(['min','max']);par={}
pairs=[(str(a).strip(),str(b).strip()) for a,b in zip(sc.old,sc.new)]+[('TATAMOTORS','TMPV'),('LTI','LTIM'),('LTIM','LTM'),('PVR','PVRINOX'),('ZOMATO','ETERNAL'),('AMARAJABAT','ARE&M'),('GET&D','GVT&D')]
for a,b in pairs:
    if a in rg.index and b in rg.index and a!=b and -3<=(rg['min'][b]-rg['max'][a]).days<=20: par[a]=b
def root(s):
    k=0
    while s in par and k<9: s=par[s];k+=1
    return s
p['id']=p.sym.map({s:root(s) for s in rg.index});print('joined symbols',len(par))
p=p.sort_values(['id','date']).drop_duplicates(['id','date'],keep='last').reset_index(drop=True)
j=(p.id.shift()==p.id)&(p.sym.shift()!=p.sym);jr=(p.o/p.c.shift())[j];print('joins with a jump',p[j][['sym','date']].assign(r=jr)[(jr<.75)|(jr>1.4)].to_string())
p['cum']=p.groupby('id').f.transform(lambda s:s[::-1].cumprod()[::-1].shift(-1).fillna(1))
for k in 'ohlc': p['a'+k]=p[k]*p.cum
p.to_parquet(out+'/prices.parquet')
