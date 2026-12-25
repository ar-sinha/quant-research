"""Score calls. usage: 06_score.py PRICES CALLS FREE NIFTY.csv OUTDIR [HORIZON_DAYS]
Rules fixed before any broker-level result was looked at:
 entry  = first close after the headline (same day if seen before 15:30 IST)
 exit   = last close on or before entry + horizon (default 365 calendar days); delisted or merged stocks exit at their last traded price
 right direction = price up for a buy-type call, down for a sell-type call; also versus Nifty 50 and versus similar stocks
 target hit = intraday high (low for sells) reaches the target at any time in the window; also close at or past target on the last day
 similar stocks = same date, same quintile of trailing turnover and same tercile of trailing volatility"""
import sys,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
px,ca,fr,nf,out=sys.argv[1:6];HZ=int(sys.argv[6]) if len(sys.argv)>6 else 365
UP={'buy','strong buy','accumulate','add','overweight','outperform','upgrade to buy','trading buy','long'};DN={'sell','strong sell','reduce','underweight','underperform','short'}
p=pd.read_parquet(px)
W={k:p.pivot(index='date',columns='id',values=k) for k in ['ac','ah','al','to','cum']}
D=W['ac'].index;ids=W['ac'].columns;ix={s:i for i,s in enumerate(ids)}
C=W['ac'].ffill().to_numpy();raw=W['ac'].notna().to_numpy();H=W['ah'].to_numpy();L=W['al'].to_numpy()
last=np.array([np.flatnonzero(raw[:,j])[-1] for j in range(len(ids))]);firsti=np.array([np.flatnonzero(raw[:,j])[0] for j in range(len(ids))])
CUM=W['cum'].bfill().ffill().to_numpy()
TO=W['to'].fillna(0).rolling(60,min_periods=20).median().to_numpy()
r=np.log(W['ac'].ffill()).diff().clip(-.3,.3);VOL=(r.rolling(120,min_periods=40).std()*np.sqrt(252)).to_numpy()
n=pd.read_csv(nf);n.columns=[c.lower() for c in n.columns]
dc=[c for c in n.columns if 'date' in c][0];cc=[c for c in n.columns if 'clos' in c or c in('price','value')][0]
n=pd.Series(pd.to_numeric(n[cc].astype(str).str.replace(',','')).values,index=pd.to_datetime(n[dc],format='mixed')).sort_index();N=n[~n.index.duplicated()].reindex(D,method='ffill').to_numpy()
a=pd.read_parquet(ca);b=pd.read_parquet(fr);x=pd.concat([a,b],ignore_index=True)
s2id=p.drop_duplicates('sym',keep='last').set_index('sym').id
F={};F['parsed headlines']=len(x)
x=x[x.broker.notna()];F['named broker']=len(x)
x=x[x.sym.notna()].copy();F['matched to a listed stock']=len(x)
x=x[x.sym!='MAJESCO']   # Rs 974 special dividend on a Rs 986 share makes its price series meaningless
x['id']=x.sym.map(s2id);x['side']=np.where(x.rating.isin(UP),1,np.where(x.rating.isin(DN),-1,0))
F['neutral or hold (dropped)']=int((x.side==0).sum());x=x[x.side!=0]
# stale re-crawls: article ids rise with time, so an id far below the day's level is an old story
x=x.sort_values('ist')
aid=x.url.str.extract(r'articleshow/(\d+)')[0].fillna(x.url.str.extract(r'-(\d{6,9})\.html')[0]).astype(float)
x['aid']=aid
st=pd.Series(False,index=x.index)
for s in ('ET','MC'):
    q=x.aid[x.src==s].dropna();rel=q/q.rolling(61,center=True,min_periods=10).median()-1
    st[q.index[rel<-.02]]=True      # about a month or more behind the day's ids
F['old stories re-crawled (dropped)']=int(st.sum());x=x[~st]
fmt=x.fmt.map({'std':0,'free_title':1,'headline':2,'free_desc':3});x=x.assign(fo=fmt)
# same broker, stock and side within 10 days is one call; keep the earliest date and the best-formatted target
x=x.sort_values(['broker','id','side','ist']);g=(x.groupby(['broker','id','side']).ist.diff()>pd.Timedelta(days=10)).astype(int)
x['ep']=g.groupby([x.broker,x.id,x.side]).cumsum()
x['t2']=x.groupby(['broker','id','side','ep']).target.transform('first')
x['nsrc']=x.groupby(['broker','id','side','ep']).src.transform('nunique');x['anyMC']=x.assign(m=x.src=='MC').groupby(['broker','id','side','ep']).m.transform('any')
x=x.drop_duplicates(['broker','id','side','ep']);x['target']=x.t2
F['distinct buy or sell calls']=len(x)
dv=D.to_numpy();t=x.ist+pd.Timedelta(hours=8.5)   # 15:30 IST rolls to the next date
ei=np.searchsorted(dv,t.dt.normalize().to_numpy());xi=np.searchsorted(dv,(pd.Series(dv).reindex(np.minimum(ei,len(dv)-1)).values+np.timedelta64(HZ,'D')),side='right')-1
x['ei']=ei;x['xi']=xi;x=x[ei<len(dv)];mat=dv[x.ei]+np.timedelta64(HZ,'D')<=dv[-1]
F['window finished']=int(mat.sum());x=x[mat].copy()
j=x.id.map(ix).to_numpy();e=x.ei.to_numpy()
okp=(firsti[j]<=e)&(last[j]>=e)&~np.isnan(C[e,j]);F['priced on entry day']=int(okp.sum());x=x[okp].copy()
R=[]
qc={}
def peers(e):
    if e in qc: return qc[e]
    ok=raw[max(0,e-5):e+1].any(0)&(TO[e]>10)&(firsti<=e-40)&~np.isnan(VOL[e])   # traded over Rs 10 lakh a day
    k=np.flatnonzero(ok);tq=pd.qcut(TO[e,k],5,labels=False);v=np.zeros(len(k),int)
    for q in range(5): m=tq==q;v[m]=pd.qcut(VOL[e,k][m],3,labels=False)
    qc[e]=(k,tq,v,np.quantile(TO[e,k],[.2,.4,.6,.8]));return qc[e]
MX={}
for o in x.itertuples():
    jx=ix[o.id];e=o.ei;z=min(o.xi,max(last[jx],e+1));z=min(z,len(D)-1)
    ent=C[e,jx];ret=C[z,jx]/ent-1;nif=N[z]/N[e]-1
    if (e,z) not in MX: MX[(e,z)]=(np.nanmax(H[e+1:z+1],0)/C[e],np.nanmin(L[e+1:z+1],0)/C[e]) if z>e else None
    hi,lo=MX[(e,z)];k,tq,v,_=peers(e)
    w=np.flatnonzero(k==jx)
    if len(w): pk=k[(tq==tq[w[0]])&(v==v[w[0]])]
    else: pk=k[tq==min(4,np.searchsorted(peers(e)[3],TO[e,jx]))] if not np.isnan(TO[e,jx]) else k[tq==0]
    pk=pk[pk!=jx];pr=C[z,pk]/C[e,pk]-1
    d=dict(ret=ret,nifty=nif,peer=np.nanmean(np.clip(pr,-1,5)),peermed=np.nanmedian(pr),exp_dir=np.nanmean(np.sign(pr)==o.side),exp_nif=np.nanmean((pr-nif)*o.side>0),npeer=len(pk),exitdate=D[z],entrydate=D[e],turn=TO[e,jx],vol=VOL[e,jx])
    if o.target and o.target==o.target:
        tg=o.target*CUM[e,jx];u=tg/ent-1;d['up']=u
        good=(0<u*o.side)and(u<2)and(u>-.7);d['tgt_ok']=good
        if good:
            d['hit']=hi[jx]>=1+u if o.side>0 else lo[jx]<=1+u
            d['hit_end']=(ret-u)*o.side>=0
            pp=(hi[pk]>=1+u) if o.side>0 else (lo[pk]<=1+u);d['exp_hit']=np.nanmean(pp)
            d['exp_end']=np.nanmean((pr-u)*o.side>=0)
    R.append(d)
x=pd.concat([x.reset_index(drop=True),pd.DataFrame(R)],axis=1)
x['dir']=(x.ret*x.side>0);x['beat_nifty']=((x.ret-x.nifty)*x.side>0);x['beat_peer']=((x.ret-x.peermed)*x.side>0)
x['exn']=(x.ret-x.nifty)*x.side;x['exp']=(x.ret.clip(-1,5)-x.peer)*x.side
F['usable target (beyond entry price)']=int((x.get('tgt_ok')==True).sum())
x.to_parquet(f'{out}/scored_{HZ}.parquet');pd.Series(F).to_csv(f'{out}/funnel_{HZ}.csv');print(pd.Series(F).to_string())
