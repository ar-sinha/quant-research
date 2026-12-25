"""Robustness of the source ranking. usage: 09_robust.py open.parquet close.parquet noslip.parquet OUTDIR"""
import sys,pandas as pd,numpy as np
O,C,N=[pd.read_parquet(p) for p in sys.argv[1:4]];out=sys.argv[4]
def prep(x):
    x=x.copy();x['skill']=np.where(x.dir.abs()==1,(x.ret*x.dir>0).astype(float)-x.exp_dir,np.nan);x['xp']=x.pnl-x.bpnl;return x
O,C,N=prep(O),prep(C),prep(N);O=O.sort_values('date');m=O.date.dt.to_period('M')
S={'main':O,'enter at close':C,'no slippage':N,'published strikes only':O[O.strikes_known.astype(bool)],'without 2020':O[O.date.dt.year>2020],'stocks only':O[~O.idx.astype(bool)],'indices only':O[O.idx.astype(bool)],'one call per symbol per month per source':O[~pd.DataFrame(dict(h=O.house,s=O.sym,m=m)).duplicated()],'before 2023-07':O[O.date<'2023-07-01'],'from 2023-07':O[O.date>='2023-07-01']}
big=['BusinessLine','ET F&O Radar','HDFC Securities','Moneycontrol Option Strategy'];R=[]
def se(v,d):
    v=v.dropna()
    if len(v)<10: return np.nan
    g=d.loc[v.index,'date'].dt.to_period('M');e=(v-v.mean()).groupby(g).sum();G=len(e);return np.sqrt((e**2).sum())/len(v)*np.sqrt(G/(G-1))
for k,d in S.items():
    for h in ['All']+big:
        q=(d if h=='All' else d[d.house==h]).reset_index(drop=True)
        if q.skill.notna().sum()<10: continue
        R.append(dict(test=k,source=h,dir_calls=q.skill.notna().sum(),skill=q.skill.mean(),skill_se=se(q.skill,q),trades=q.xp.notna().sum(),win=(q.pnl.dropna()>0).mean(),pnl=q.pnl.mean(),xp=q.xp.mean(),xp_se=se(q.xp,q)))
r=pd.DataFrame(R);r['t_skill']=r.skill/r.skill_se;r['t_xp']=r.xp/r.xp_se;r.to_csv(out+'/robustness.csv',index=False);print(r.round(4).to_string())
p=O.pnl.dropna().sort_values();print('mean',p.mean(),'drop best 1%',p.iloc[:-6].mean(),'drop both 1%',p.iloc[6:-6].mean(),'share<0',(p<0).mean())
# follow the leader: each month use the source with best past average excess P&L (at least 15 finished trades)
y=O[O.house.isin(big)&O.xp.notna()].copy();end=pd.to_datetime(y.exit);W=[]
for mm,g in y.groupby(y.date.dt.to_period('M')):
    past=y[end<mm.start_time].groupby('house').xp.agg(['mean','size']);past=past[past['size']>=15]
    av=[h for h in past.index if h in set(g.house)]
    if len(av)<2: continue
    b=past.loc[av,'mean'].idxmax();W.append((str(mm),b,g[g.house==b].xp.mean(),g[g.house.isin(av)&(g.house!=b)].xp.mean()))
w=pd.DataFrame(W,columns=['month','leader','leader_xp','others_xp']);w.to_csv(out+'/follow_leader.csv',index=False);print(len(w),w[['leader_xp','others_xp']].mean().to_dict(),(w.leader_xp>w.others_xp).mean())
