"""Rank sources and test skill versus luck. usage: 08_analyse.py scored.parquet OUTDIR"""
import sys,os,pandas as pd,numpy as np
from scipy import stats
x=pd.read_parquet(sys.argv[1]);out=sys.argv[2];os.makedirs(out,exist_ok=True)
x['ok']=np.where(x.dir.abs()==1,(x.ret*x.dir>0).astype(float),np.nan);x['skill']=x.ok-x.exp_dir
x['win']=np.where(x.pnl.notna(),(x.pnl>0).astype(float),np.nan);x['xp']=x.pnl-x.bpnl;x['xwin']=x.win-x.bwin
x['y']=x.date.dt.year;x['m']=x.date.dt.to_period('M').astype(str)
def cse(v,g):
    v=v.dropna();g=g[v.index];e=(v-v.mean()).groupby(g).sum();n=len(v);G=len(e);return np.sqrt((e**2).sum())/n*np.sqrt(G/(G-1)) if G>2 else np.nan
def row(d):
    o=dict(calls=len(d),first=str(d.date.min())[:7],last=str(d.date.max())[:7],index_share=d.idx.mean(),bullish=(d.dir==1).mean(),dir_calls=d.ok.notna().sum(),right=d.ok.mean(),exp_right=d.exp_dir.mean(),skill=d.skill.mean(),skill_se=cse(d.skill,d.m),
      trades=d.pnl.notna().sum(),known=int(d.strikes_known.sum()),profitable=d.win.mean(),exp_profitable=d[d.pnl.notna()].bwin.mean(),mean_pnl=d.pnl.mean(),med_pnl=d.pnl.median(),pnl_se=cse(d.pnl,d.m),bench_pnl=d[d.pnl.notna()].bpnl.mean(),xp=d.xp.mean(),xp_se=cse(d.xp,d.m),sum_ex_best5=(d.pnl.dropna().sort_values().iloc[:-5].mean() if d.pnl.notna().sum()>20 else np.nan))
    return pd.Series(o)
T=x.groupby('house').apply(row,include_groups=False).sort_values('calls',ascending=False)
for a,b,c in(('p_skill','skill','skill_se'),('p_xp','xp','xp_se'),('p_pnl','mean_pnl','pnl_se')): T[a]=2*stats.norm.sf(np.abs(T[b].astype(float)/T[c].astype(float)))
R=T[T.calls>=30].copy()
for a in('p_skill','p_xp','p_pnl'): R['q'+a[1:]]=stats.false_discovery_control(R[a].astype(float))
T.to_csv(out+'/sources_all.csv');R.to_csv(out+'/sources_ranked.csv');A=row(x);A.to_frame('all').to_csv(out+'/overall.csv')
pd.set_option('display.width',250);print(A.to_string());print(R.T.to_string());print(T[T.calls<30][['calls','dir_calls','right','exp_right','trades','profitable','mean_pnl','xp']].to_string())
def g(k,n): 
    t=x.assign(_k=x[k]).groupby('_k').apply(row,include_groups=False)[['calls','dir_calls','right','exp_right','skill','skill_se','trades','profitable','exp_profitable','mean_pnl','pnl_se','bench_pnl','xp','xp_se']];t.to_csv(f'{out}/by_{n}.csv');print('--',n);print(t.astype(float).round(4).to_string())
g('struct','structure');g('dir','direction');g('y','year');x['ix']=np.where(x.idx,'index','stock');g('ix','underlying')
x['fam']=x.struct.map(lambda s:'futures' if 'future' in s else 'bought option' if s in('long call','long put','long strangle','long straddle') else 'sold or range' if s in('short strangle','short call','short straddle','short put','condor','iron butterfly') else 'spread or other');g('fam','family')
print('--house x year');H=x[x.house.isin(R.index)];print(H.pivot_table(index='house',columns='y',values='skill',aggfunc=['mean','count']).round(2).to_string())
print(H.groupby(['house','fam']).agg(n=('pnl','count'),win=('win','mean'),pnl=('pnl','mean'),xp=('xp','mean'),right=('ok','mean'),exp=('exp_dir','mean')).round(4).to_string())
# do sources differ more than chance? shuffle sources within year x underlying
rng=np.random.default_rng(3)
for c in('skill','xp'):
    k=H[H[c].notna()].copy();gr=(k.y.astype(str)+k.ix).to_numpy();v=k[c].to_numpy();v=np.clip(v,*np.quantile(v,[.01,.99]));h=k.house.to_numpy();I=[np.flatnonzero(gr==a) for a in np.unique(gr)]
    def s(h): return sum((h==a).sum()*(v[h==a].mean()-v.mean())**2 for a in R.index if (h==a).any())
    o=s(h);P=[]
    for _ in range(2000):
        q=h.copy()
        for i in I:q[i]=h[rng.permutation(i)]
        P.append(s(q))
    print('do sources differ?',c,'p=',(1+sum(np.array(P)>=o))/2001)
half={}
for h,d in H.groupby('house'):
    d=d.sort_values('date');n=len(d)//2;half[h]=dict(skill1=d.skill[:n].mean(),skill2=d.skill[n:].mean(),xp1=d.xp[:n].mean(),xp2=d.xp[n:].mean(),pnl1=d.pnl[:n].mean(),pnl2=d.pnl[n:].mean())
h=pd.DataFrame(half).T;h.to_csv(out+'/halves.csv');print(h.round(4).to_string())
x.to_parquet(out+'/scored.parquet')
