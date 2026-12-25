"""Broker tables, significance and robustness. usage: 07_analyse.py SCORED_365 SCORED_182 OUTDIR [MIN_TARGET_DISTANCE]
MIN_TARGET_DISTANCE 0.10 is the main sample: it drops short-term trading calls, which a 12-month window flatters. Calls without a stated target stay in."""
import sys,numpy as np,pandas as pd
from scipy import stats
f,f6,out=sys.argv[1:4];MIN=float(sys.argv[4]) if len(sys.argv)>4 else 0
def rd(f):
    x=pd.read_parquet(f);return x if MIN==0 else x[x.up.isna()|((x.up*x.side)>=MIN)]
x=rd(f);x6=rd(f6)
FOR=['Jefferies','CLSA','Nomura','UBS','Citi','Goldman Sachs','Morgan Stanley','Macquarie','JPMorgan','BofA','HSBC','Credit Suisse','Bernstein','Investec','Deutsche Bank','Daiwa']
def prep(x):
    x=x.copy();x['m']=x.entrydate.dt.to_period('M').astype(str);x['q']=x.entrydate.dt.to_period('Q').astype(str);x['y']=x.entrydate.dt.year
    for c in ('dir','beat_nifty','beat_peer'): x[c]=x[c].astype(float)
    x['T']=x.tgt_ok.eq(True);x['hit']=x.hit.astype(float).where(x['T']);x['hit_end']=x.hit_end.astype(float).where(x['T'])
    x['dskill']=x.dir-x.exp_dir;x['hskill']=x.hit-x.exp_hit;x['foreign']=x.broker.isin(FOR);return x
x=prep(x);x6=prep(x6)
def se(v,a,b):
    v=v-v.mean();n=len(v)
    g=lambda k:(v.groupby(k).sum()**2).sum()
    V=(g(a)+g(b)-g(a.astype(str)+'|'+b.astype(str)))/n**2
    return np.sqrt(max(V,(v**2).sum()/n**2))
def summ(d):
    r={'calls':len(d),'stocks':d.id.nunique(),'buy_share':(d.side>0).mean(),'right_direction':d.dir.mean(),'exp_direction':d.exp_dir.mean(),'beat_nifty':d.beat_nifty.mean(),'beat_similar':d.beat_peer.mean()}
    r['beat_similar_se']=se(d.beat_peer,d.id,d.q)
    h=d[d['T']];r.update(target_calls=len(h),avg_upside=(h.up*h.side).median(),target_hit=h.hit.mean(),exp_target_hit=h.exp_hit.mean(),hit_skill=h.hskill.mean(),hit_skill_se=se(h.hskill,h.id,h.q) if len(h)>5 else np.nan,at_target_on_date=h.hit_end.mean())
    r.update(median_ret=(d.ret*d.side).median(),mean_ret=(d.ret*d.side).mean(),mean_vs_nifty=d.exn.mean(),mean_vs_similar=d.exp.mean(),mean_vs_similar_se=se(d.exp,d.id,d.q),median_vs_nifty=d.exn.median())
    return pd.Series(r)
def tab(x,mn=1):
    t=x.groupby('broker').apply(summ,include_groups=False);t=t[t.calls>=mn]
    t['z_beat']=(t.beat_similar-.5)/t.beat_similar_se;t['z_hit']=t.hit_skill/t.hit_skill_se;t['z_ret']=t.mean_vs_similar/t.mean_vs_similar_se
    return t
pd.set_option('display.width',250);pd.set_option('display.max_columns',40)
A=summ(x);print('ALL\n',A.round(3).to_string());A.to_csv(out+'/overall.csv')
g=pd.DataFrame({'buy calls':summ(x[x.side>0]),'sell calls':summ(x[x.side<0]),'foreign houses':summ(x[x.foreign]),'domestic houses':summ(x[~x.foreign]),'foreign buys':summ(x[x.foreign&(x.side>0)]),'foreign sells':summ(x[x.foreign&(x.side<0)]),**{str(y):summ(d) for y,d in x.groupby('y')}});g.to_csv(out+'/groups.csv');print(g.round(3).to_string())
T=tab(x);
# empirical-Bayes shrinkage of the beat-similar rate and the target-hit skill towards the all-broker mean
R=T[T.calls>=100].copy()
def eb(v,s):
    w=1/s**2;mu=(w*v).sum()/w.sum();
    for _ in range(50):
        tau=max(0,((v-mu)**2-s**2).mul(1/(s**2+0)**1).sum()/(1/s**2).sum()) ;w=1/(s**2+tau);mu=(w*v).sum()/w.sum()
    return mu+(v-mu)*tau/(tau+s**2),np.sqrt(tau),mu
for c in ('beat_similar','hit_skill','mean_vs_similar'):
    e,tau,mu=eb(R[c],R[c+'_se']);R[c+'_shrunk']=e
    Q=(((R[c]-(R[c]/R[c+'_se']**2).sum()/(1/R[c+'_se']**2).sum())/R[c+'_se'])**2).sum();print(f'{c}: true spread sd {tau:.4f} mean {mu:.4f} Q={Q:.1f} df={len(R)-1} p={stats.chi2.sf(Q,len(R)-1):.4f}')
R['p_beat']=2*stats.norm.sf(R.z_beat.abs());R['p_hit']=2*stats.norm.sf(R.z_hit.abs());R['p_ret']=2*stats.norm.sf(R.z_ret.abs())
def bh(p):
    o=p.sort_values();n=len(o);q=(o*n/np.arange(1,n+1))[::-1].cummin()[::-1];return q.reindex(p.index).clip(upper=1)
for k in('beat','hit','ret'): R['q_'+k]=bh(R['p_'+k])
R=R.sort_values('beat_similar_shrunk',ascending=False);R.to_csv(out+'/broker_ranked.csv');T[(T.calls>=30)&(T.calls<100)].sort_values('beat_similar',ascending=False).to_csv(out+'/broker_small_samples.csv');T.to_csv(out+'/broker_all.csv')
sh=['calls','buy_share','right_direction','exp_direction','beat_nifty','beat_similar','beat_similar_se','target_calls','avg_upside','target_hit','exp_target_hit','hit_skill','hit_skill_se','at_target_on_date','median_ret','median_vs_nifty','mean_vs_nifty','mean_vs_similar','mean_vs_similar_se']
print(R[sh].round(3).to_string());print(R[['beat_similar_shrunk','hit_skill_shrunk','mean_vs_similar_shrunk','q_beat','q_hit','q_ret']].round(3).to_string());print(T[(T.calls>=30)&(T.calls<100)][sh].round(3).to_string())
# permutation: shuffle broker labels within quarter and side
rng=np.random.default_rng(7);k=x[x.broker.isin(R.index)].reset_index(drop=True);bc=pd.Categorical(k.broker).codes;nb=len(R)
grp=(k.q+k.side.astype(str)).to_numpy();gi=[np.flatnonzero(grp==z) for z in np.unique(grp)]
for c in ('dir','beat_peer','exp','hskill'):
    v=k[c].to_numpy(float);ok=~np.isnan(v)
    adj=v.copy()
    for i in gi: adj[i]=v[i]-np.nanmean(v[i]) if ok[i].any() else np.nan
    def st(b): n=np.bincount(b[ok],minlength=nb);m=np.bincount(b[ok],adj[ok],minlength=nb)/n;return (n*m**2).sum()
    o=st(bc);P=[]
    for _ in range(2000):
        b=bc.copy()
        for i in gi: b[i]=b[rng.permutation(i)]
        P.append(st(b))
    print('permutation: do houses differ?',c,'p =',(1+sum(np.array(P)>=o))/2001)
# persistence
mid='2023-01-01';a=tab(x[x.entrydate<mid]);b=tab(x[x.entrydate>=mid]);ix=[i for i in a.index if i in b.index and a.calls[i]>=50 and b.calls[i]>=50]
P=pd.DataFrame({c+s:t.loc[ix,c] for c in('calls','right_direction','beat_similar','target_hit','hit_skill','mean_vs_similar') for s,t in(('_early',a),('_late',b))});P.to_csv(out+'/persistence.csv');print(P.round(3).to_string())
for c in('right_direction','beat_similar','target_hit','hit_skill','mean_vs_similar'): print('rank correlation early vs late',c,stats.spearmanr(P[c+'_early'],P[c+'_late']))
# robustness
fc=x.sort_values('entrydate');keep=[];lastd={}
for i,r in zip(fc.index,fc.itertuples()):
    kk=(r.broker,r.id,r.side)
    if kk not in lastd or (r.entrydate-lastd[kk]).days>=365: keep.append(i);lastd[kk]=r.entrydate
liq=x.turn>=x.turn.median()
V={'base':x,'one call per stock per year':x.loc[keep],'Moneycontrol research reports only':x[x.anyMC==True],'excluding 2020':x[x.y>2020],'buys only':x[x.side>0],'more traded half':x[liq],'less traded half':x[~liq],'6-month horizon':x6}
o={}
for n,d in V.items():
    t=tab(d[d.broker.isin(R.index)]);t=t[t.calls>=40]
    for c in('beat_similar','hit_skill','right_direction','target_hit','mean_vs_similar','calls'): o[(c,n)]=t[c]
O=pd.DataFrame(o).reindex(R.index);O.to_csv(out+'/robustness.csv')
for c in('beat_similar','hit_skill','mean_vs_similar'): print(c);print(O[c].round(3).to_string());print('rank corr with base',O[c].corr(method='spearman')['base'].round(2).to_dict())
rob=pd.DataFrame({n:summ(d) for n,d in V.items()});rob.to_csv(out+'/robustness_overall.csv');print(rob.round(3).to_string())

# walk-forward: can last year's record pick next quarter's better houses? Only calls whose 12 months had ended are used.
def wf(col,x=x,minc=40):
    rows=[]
    for q in sorted(x.q.unique()):
        s=pd.Period(q).start_time;pastx=x[(x.exitdate<s)&x[col].notna()]
        g=pastx.groupby('broker')[col].agg(['mean','count']);g=g[g['count']>=minc]
        if len(g)<6: continue
        n=max(2,len(g)//3);o=g['mean'].sort_values();now=x[x.q==q]
        for lab,B in(('top third',o.index[-n:]),('bottom third',o.index[:n]),('top one',o.index[-1:])): rows.append(now[now.broker.isin(B)].assign(grp=lab))
    w=pd.concat(rows);return w.groupby('grp').apply(summ,include_groups=False)
W=pd.concat({c:wf(c) for c in('hit','hskill','beat_peer','exp')});W.to_csv(out+'/walk_forward.csv')
print('WALK FORWARD');print(W[['calls','target_calls','avg_upside','target_hit','exp_target_hit','hit_skill','hit_skill_se','right_direction','exp_direction','beat_similar','beat_similar_se','mean_vs_similar','mean_vs_similar_se','mean_vs_nifty']].round(3).to_string())
ub=x[x['T']].assign(b=lambda d:pd.cut(d.up*d.side,[0,.05,.1,.15,.2,.3,.5,2])).groupby(['side','b'],observed=True).agg(n=('hit','size'),hit=('hit','mean'),expected=('exp_hit','mean'),end=('hit_end','mean'),ret=('ret','median')).round(3);ub.to_csv(out+'/hit_by_distance.csv');print(ub)
