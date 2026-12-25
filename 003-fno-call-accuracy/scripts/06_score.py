"""Score multi-day F&O calls. usage: 06_score.py calls.csv scored.parquet [o|c]
Rules set before any source-level result was viewed:
 entry   first tradable price after the headline: day's open if seen before 09:15 IST, day's close if in market hours, else next open. Option 'c' enters at that day's close.
 horizon stock calls: the month named, else first monthly expiry at least 7 days away. Index calls: date named, else first weekly expiry at least 2 days away (HDFC Securities and BusinessLine index calls: monthly unless the text says weekly).
 direction  future's price at expiry against entry, in the called direction. Benchmark: share of all other stock futures (same volatility third) that moved that way in the same window; for an index, share of same-length windows starting within 125 trading days either side.
 trade P&L  the published strikes if given, else a standard version of the named structure at typical published distances; held to expiry; after costs; as % of contract value.
 benchmark P&L  the same structure bought on every other F&O stock the same day; for an index, on the same index on other days within 125 trading days with the same days to expiry (+-1)."""
import sys;sys.path.insert(0,'scripts')
from fo import *
import warnings;warnings.filterwarnings('ignore')
MODE=sys.argv[3] if len(sys.argv)>3 else 'o'
MON=['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec']
oi=pd.read_parquet('fo/optidx.parquet');os_=pd.read_parquet('fo/optstk.parquet')
for q in(oi,os_): q['o']=np.where(q.o>0,q.o,q.c)
OI={s:{k:g for k,g in d.groupby(['date','expiry'])} for s,d in oi.groupby('sym')}
IEXP={s:np.array(sorted({e for _,e in d})) for s,d in OI.items()}
OS={k:g for k,g in os_.groupby(['date','expiry'])}
# trailing volatility from front-month settle changes
fr=f.sort_values(['sym','date','expiry']).drop_duplicates(['sym','date']);rr=np.log(fr.settle/fr.groupby('sym').settle.shift()).clip(-.2,.2);fr['v']=rr.groupby(fr.sym).transform(lambda s:s.rolling(60,min_periods=20).std())
VOL={d:g.set_index('sym').v for d,g in fr[['date','sym','v']].groupby('date')}
def spot_exp(sym,e):
    """settlement level on an expiry date: monthly future's final settlement, else put-call parity from near-the-money closes"""
    k=(sym,e)
    if k in FX and e in FX[k].index: return float(FX[k].loc[e,'settle'])
    g=OI.get(sym,{}).get((e,e))
    if g is None: return np.nan
    if g.und.notna().any(): return float(g.und.dropna().iloc[0])
    ar=arr(g,'c');k,i,j=np.intersect1d(ar['C'][0],ar['P'][0],return_indices=True)
    if len(k)<3: return np.nan
    c=ar['C'][1][i];p=ar['P'][1][j];m=np.argsort(c+p)[:6];return float(np.median((k+c-p)[m]))
STK={'bull spread':[(0,'C',1),(.03,'C',-1)],'bear spread':[(0,'P',1),(-.03,'P',-1)],'long call':[(.01,'C',1)],'long put':[(-.005,'P',1)],'short strangle':[(.12,'C',-1),(-.10,'P',-1)],'long strangle':[(.03,'C',1),(-.04,'P',1)],'long straddle':[(0,'C',1),(0,'P',1)],'short straddle':[(0,'C',-1),(0,'P',-1)],'condor':[(.05,'C',-1),(.08,'C',1),(-.05,'P',-1),(-.08,'P',1)],'iron butterfly':[(0,'C',-1),(0,'P',-1),(.05,'C',1),(-.05,'P',1)],'short call':[(.10,'C',-1)],'ratio':[(0,'C',1),(.04,'C',-2)],'covered call':[(0,'F',1),(.04,'C',-1)],'long future':[(0,'F',1)],'short future':[(0,'F',-1)]}
IX=dict(STK);IX.update({'bull spread':[(0,'C',1),(.01,'C',-1)],'bear spread':[(0,'P',1),(-.01,'P',-1)],'long call':[(0,'C',1)],'long put':[(0,'P',1)],'short strangle':[(.02,'C',-1),(-.02,'P',-1)],'long strangle':[(.01,'C',1),(-.01,'P',1)],'condor':[(.02,'C',-1),(.03,'C',1),(-.02,'P',-1),(-.03,'P',1)],'iron butterfly':[(0,'C',-1),(0,'P',-1),(.02,'C',1),(-.02,'P',1)],'ratio':[(0,'C',1),(.015,'C',-2)],'call butterfly':[(0,'C',1),(.01,'C',-2),(.02,'C',1)],'put butterfly':[(0,'P',1),(-.01,'P',-2),(-.02,'P',1)],'bear call spread':[(0,'C',-1),(.01,'C',1)],'bull put spread':[(0,'P',-1),(-.01,'P',1)],'short put':[(-.01,'P',-1)]})
SLIP=float(sys.argv[4]) if len(sys.argv)>4 else 1. # slippage multiplier
def stt(d): return (.0005,.0005) if d<pd.Timestamp('2023-04-01') else (.0005,.000625) if d<pd.Timestamp('2024-10-01') else (.0002,.001) if d<pd.Timestamp('2026-04-01') else (.0005,.0015)
def futstt(d): return .0001 if d<pd.Timestamp('2023-04-01') else .000125 if d<pd.Timestamp('2024-10-01') else .0002 if d<pd.Timestamp('2026-04-01') else .0005
def pnl(g,S,X,legs,d,idx,pc,exact=None):
    """per unit P&L after costs / S, share flag of a valid price set"""
    slip=(.005 if idx else .02)*SLIP;tot=0.;cost=0.;used=[]
    C=P=None
    for i,(m,t,q) in enumerate(legs):
        if t=='F': tot+=q*(X-S);cost+=S*(.0003+futstt(d)+.0002);continue
        a=g[t]
        if a is None or not len(a[0]): return np.nan
        K=exact[i] if exact else S*(1+m);j=np.abs(a[0]-K).argmin();k=a[0][j]
        if abs(k/K-1)>(.0001 if exact else (.006 if idx else .02)): return np.nan
        if (t,k) in used and len(legs)>1 and not exact: return np.nan
        used.append((t,k));px=a[1][j];iv=max(X-k,0) if t=='C' else max(k-X,0)
        tot+=q*(iv-px);cost+=abs(q)*(px*(slip+.0005)+ (px*stt(d)[1] if q<0 else iv*(.00125 if d<pd.Timestamp('2026-04-01') else .0015)))
    return (tot-cost)/S
def arr(g,pc,minvol=1):
    r={};T=g.typ.to_numpy();V=g.vol.to_numpy();K=g.strike.to_numpy();Q=g[pc].to_numpy()
    for t in 'CP':
        m=(T==t)&(V>=minvol);o=np.argsort(K[m]);r[t]=(K[m][o],Q[m][o])
    return r
idxcache={}
PRE={}
def pre(sym):
    if sym not in PRE:
        L=[];fr1=fr[fr.sym==sym].set_index('date').o
        for (d,e),g in OI[sym].items():
            if d not in fr1.index: continue
            X=SP(sym,e)
            if X!=X: continue
            ar=arr(g,'o',50);L.append((d,DAYS.get_loc(d),(e-d).days,X,PARA(ar,fr1[d]),ar))
        PRE[sym]=L
    return PRE[sym]
def idxpnl(sym,st,tte,i0):
    key=(sym,st,tte)
    if key not in idxcache:
        o={}
        for d,i,n,X,S0,ar in pre(sym):
            if abs(n-tte)<=1: o[i]=pnl(ar,S0,X,IX[st],d,True,'o')
        idxcache[key]=pd.Series(o,dtype=float).sort_index()
    s=idxcache[key];s=s[(s.index>=i0-125)&(s.index<=i0+125)&(s.index!=i0)];return s
spc={};sk={}
def stk(d,e,pc):
    if (d,e,pc) not in sk: sk[d,e,pc]={a:arr(g,pc) for a,g in OS[d,e].groupby('sym')}
    return sk[d,e,pc]
def SP(s,e):
    if (s,e) not in spc: spc[s,e]=spot_exp(s,e)
    return spc[s,e]
def PARA(ar,S):
    """level implied by near-the-money call and put prices for this expiry (falls back to the future)"""
    kc,pc_=ar['C'];kp,pp=ar['P'];k,i,j=np.intersect1d(kc,kp,return_indices=True);m=np.abs(k/S-1)<.012
    if m.sum()<3: return S
    v=np.median((k+pc_[i]-pp[j])[m]);return v if abs(v/S-1)<.012 else S
x=pd.read_csv(sys.argv[1],parse_dates=['ist'],keep_default_na=False);out=[];why={}
def miss(k): why[k]=why.get(k,0)+1
for r in x.itertuples():
    e=entry(r.ist)
    if e is None or r.ist<pd.Timestamp('2020-04-10'): miss('before or after price data');continue
    d,pc=e;pc='c' if MODE=='c' else pc;g=ONDAY[d];sy=[s for s in r.sym.split('|') if s in set(g.sym)]
    if not sy: miss('no traded future that day');continue
    s=sy[0];idx=s in IDX;g=g[g.sym==s].sort_values('expiry');txt=(r.title+' '+str(r.desc)[:300]).lower();ex=list(g.expiry)
    hd=None
    if idx:
        m=re.search(r'(\d{1,2})[- ]?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*[^.]{0,12}expiry|ending on (\d{1,2})-(\w{3})',txt) or None
        L=IEXP.get(s,np.array([]));L=[z for z in L if (d,z) in OI.get(s,{})]
        if m:
            dd,mm=(m[1],m[2]) if m[1] else (m[3],m[4][:3]);y=d.year+(1 if MON.index(mm)<d.month-1 else 0);t=pd.Timestamp(y,MON.index(mm)+1,int(dd));c=[z for z in L if abs((z-t).days)<=1];hd=pd.Timestamp(c[0]) if c else None
        monthly=r.house in('HDFC Securities','BusinessLine') and 'weekly' not in txt or 'december series' in txt or 'november series' in txt
        if hd is None and s not in('NIFTY','BANKNIFTY'): monthly=True
        if hd is None and not monthly:
            c=[z for z in L if (z-d).days>=2];hd=pd.Timestamp(c[0]) if c else None
    if hd is None:
        m=re.search(r'\b(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|aug|sept?|oct|nov|dec) (expiry|series|future|call|put)',txt)
        c=[z for z in ex if m and z.month==MON.index(m[1][:3])+1 and (z-d).days>=1] or [z for z in ex if (z-d).days>=7]
        if not c: miss('no suitable expiry');continue
        hd=c[0]
    fe=[z for z in ex if z>=hd-pd.Timedelta(days=0)]
    if not fe: miss('no suitable expiry');continue
    fe=fe[0];h=FX[s,fe];h2=h[h.index<=hd]
    if hd>DAYS[-1]: miss('not finished by 3 Dec 2026');continue
    if (hd-h2.index[-1]).days>4: miss('contract stopped trading');continue
    xd=h2.index[-1];S=h.loc[d,pc];X=h2.settle.iloc[-1];k=fac(s,d,xd) ;ret=X/k/S-1
    o=dict(id=r.id,house=r.house,sym=s,dir=r.dir,struct=r.struct,strikes=r.strikes,title=r.title,url=r.url,ist=r.ist,date=d,px=pc,exit=xd,days=(xd-d).days,S=S,X=X/k,ret=ret,idx=idx,ca=k!=1)
    i0=DAYS.get_loc(d);n=DAYS.get_loc(xd)-i0;D=r.dir
    if idx:
        z=fr[fr.sym==s].set_index('date').reindex(DAYS);lv=IDXL.get(s) if 'IDXL' in globals() else None
        if lv is None:
            # chain front-month daily returns so rolls do not matter
            fs=F[s].sort_values(['expiry','date']);dr=(fs.settle/fs.groupby('expiry').settle.shift()-1);dr=fs.assign(dr=dr,or_=fs.settle/fs.o-1).sort_values(['date','expiry']).drop_duplicates('date').set_index('date')[['dr','or_']].reindex(DAYS).fillna(0)
            globals().setdefault('IDXL',{})[s]=dr;lv=dr
        a=np.log1p(lv.dr).cumsum().to_numpy();b=np.log1p(lv.or_).to_numpy();js=np.arange(max(0,i0-125),min(len(DAYS)-n,i0+126));w=np.exp(a[js+n]-a[js]+(b[js] if pc=='o' else 0))-1;w=w[js!=i0]
        o.update(exp_dir=np.mean(w*D>0) if abs(D)==1 else np.nan,bret=np.mean(w))
    else:
        q=ONDAY[d];q=q[(q.expiry==fe)&~q.sym.isin(IDX)&(q.sym!=s)&(q.vol>0)];v=VOL[d];hh=ONDAY[xd];hh=hh[hh.expiry==fe].set_index('sym').settle
        q=q.assign(X=q.sym.map(hh),v=q.sym.map(v)).dropna(subset=['X']);q['r']=q.X/[fac(a,d,xd) for a in q.sym]/q[pc]-1
        o['mkt']=q.r.mean();vv=v.get(s,np.nan)
        if vv==vv and q.v.notna().sum()>60:
            c=q.v.quantile([1/3,2/3]).to_numpy();q=q[np.searchsorted(c,q.v)==np.searchsorted(c,vv)]
        o.update(exp_dir=np.mean(q.r*D>0) if abs(D)==1 else np.nan,bret=q.r.clip(-.5,1).mean())
    # trade P&L
    T=(IX if idx else STK).get(r.struct);leg=np.nan;bm=np.nan;o['strikes_known']=False;o['trade']=T is not None and k==1
    if T is not None and k==1:
        XX=SP(s,xd) if idx else X
        gg=OI.get(s,{}).get((d,hd)) if idx else None
        if not idx and (d,hd) in OS: gg=OS[d,hd];gg=gg[gg.sym==s]
        only_f=all(t=='F' for _,t,_ in T)
        if only_f: leg=pnl(None,S,X,T,d,idx,pc)
        elif gg is not None and len(gg):
            ar=arr(gg,pc);S0=PARA(ar,S) if idx else S;ks=[a for a in r.strikes.split(';') if a];K=sorted({float(a[:-1]) for a in ks});exact=None
            if r.struct=='bull spread' and len(K)==2: exact=[K[0],K[1]]
            elif r.struct=='bear spread' and len(K)==2: exact=[K[1],K[0]]
            elif r.struct in('long call','long put') and len(K)==1: exact=K
            elif r.struct in('short strangle','long strangle') and len(K)==2: exact=[K[1],K[0]]
            if exact and max(abs(a/S-1) for a in exact)<.25:
                leg=pnl(ar,S0,XX,T,d,idx,pc,exact);o['strikes_known']=leg==leg
            if leg!=leg: leg=pnl(ar,S0,XX,T,d,idx,pc)
        if idx and s in('NIFTY','BANKNIFTY') and not only_f and r.struct in IX:
            z=idxpnl(s,r.struct,(hd-d).days,i0).dropna();bm=z.mean() if len(z)>=20 else np.nan;o['bwin']=np.mean(z>0) if len(z)>=20 else np.nan
        elif not idx:
            B=[]
            q=ONDAY[d];q=q[(q.expiry==fe)&~q.sym.isin(IDX)&(q.sym!=s)&(q.vol>0)].set_index('sym');al=stk(d,hd,pc) if not only_f and (d,hd) in OS else {}
            hh=ONDAY[xd];hh=hh[hh.expiry==fe].set_index('sym').settle
            for a in q.index:
                if a not in hh.index or (a in CA and fac(a,d,xd)!=1): continue
                if only_f: B.append(pnl(None,q.at[a,pc],hh[a],T,d,False,pc))
                elif a in al: B.append(pnl(al[a],q.at[a,pc],hh[a],T,d,False,pc))
            B=pd.Series(B,dtype=float).dropna()
            if len(B)>=20: bm=B.mean();o['bwin']=np.mean(B>0)
        elif idx and only_f:
            z=w*T[0][2]-.001;bm=z.mean();o['bwin']=np.mean(z>0)
    o['pnl']=leg;o['bpnl']=bm;out.append(o)
x=pd.DataFrame(out);x.to_parquet(sys.argv[2]);print(len(x),why)
x['ok']=np.where(x.dir.abs()==1,x.ret*x.dir>0,np.nan)
print(x[['ok','exp_dir','pnl','bpnl','bwin','days']].describe().round(4).to_string());print('trades priced',x.pnl.notna().sum(),'of',x.trade.sum(),'known strikes',x.strikes_known.sum())
