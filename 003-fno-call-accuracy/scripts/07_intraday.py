"""BusinessLine intraday Nifty / Bank Nifty futures posts. usage: 07_intraday.py intraday.jsonl out.csv
Exit is that day's futures close. Two clean entry types only:
 now      headline says 'now' or 'current level', entered at the price the post quotes in brackets after the contract name
 level    headline gives the level ('long above X', 'buy on dips at X'): filled only if the day's range reaches X, entered at X
Posts that say stay out, or give neither a quoted price nor a level, are counted but not scored."""
import sys;sys.path.insert(0,'scripts')
from fo import *
import json
num=lambda s:float(s.replace(',',''))
N=r'(\d{2},?\d{3}(?:\.\d+)?)'
R=[json.loads(l) for l in open(sys.argv[1])];out=[];cnt={}
def c(k): cnt[k]=cnt.get(k,0)+1
seen=set()
for r in R:
    t=r['title'];txt=t+' || '+r['desc'];sym='BANKNIFTY' if re.search(r'bank',t,re.I) else 'NIFTY'
    ist=pd.Timestamp(r['seen'][:19])+pd.Timedelta(hours=5.5);d=ist.normalize()
    if d<pd.Timestamp('2020-04-13') or d not in ONDAY: c('no price data that day');continue
    if (sym,d) in seen: c('second post same day');continue
    if ist.hour*60+ist.minute<555 or ist.hour*60+ist.minute>900: c('seen outside 09:15 to 15:00');continue
    seen.add((sym,d))
    g=ONDAY[d];g=g[g.sym==sym].sort_values('expiry')
    if re.search(r'stay out|stay away|wait for|on the fence|tread with caution|avoid',t,re.I) and not re.search(r'go (long|short)|buy|sell|short',t,re.I): c('advises staying out');continue
    # direction from the headline first, then the description
    U=r'\b(go(ing)? long|buy|longs?\b|bullish|accumulate|uptrend)';W=r'\b(go(ing)? short|short\b|shorts\b|sell|bearish)'
    def side(s):
        a=re.search(U,s,re.I);b=re.search(W,s,re.I)
        if a and b: return 0
        return 1 if a else -1 if b else 0
    D=side(re.sub(r'stop-?loss.*','',t)) or side(r['desc'][:260])
    if not D: c('no single clear direction');continue
    # Only unambiguous wording is scored. A bare number in the text may be a target, so it never counts as an entry.
    m=re.search(r'futures? ?\(₹?'+N+r'\)',txt,re.I);q=num(m[1]) if m else None
    f1=g.iloc[0]
    if q:
        c1=g[(g.l<=q*1.001)&(g.h>=q*.999)]
        if len(c1): f1=c1.iloc[0]
        else: q=None
    o=dict(sym=sym,date=d,ist=ist,dir=D,title=t,url=r['url'],quote=q,close=f1.settle,open=f1.o,h=f1.h,l=f1.l)
    now=re.search(r'\bnow\b|current level',t,re.I)
    a=re.search((r'(?:above|breaks? out of|break of|past|breach(?:es)?|over) ' if D>0 else r'(?:below|break of) ')+N,t,re.I)
    b=re.search((r'(?:dips?|declines?)' if D>0 else r'(?:rise|rall(?:y|ies))')+r' (?:at|to|around|near) '+N,t,re.I)
    if now:
        if not q: c('says now, but no price quoted');continue
        o.update(kind='now',entry=q)
    elif a or b:
        X=num((a or b)[1])
        if not .97<X/f1.settle<1.03: c('level not usable');continue
        up=D>0 if a else D<0
        if not (f1.h>=X if up else f1.l<=X): c('level never reached');continue
        if (f1.o-X)*(1 if up else -1)>0: c('opened beyond the level');continue
        o.update(kind='breakout' if a else 'dip or rise',entry=X)
    else: c('no exact entry in the headline');continue
    o['ret']=(o['close']/o['entry']-1)*D;out.append(o)
x=pd.DataFrame(out);x.to_csv(sys.argv[2],index=False);print(len(R),len(x),cnt)
x['win']=x.ret>0;x['y']=x.date.dt.year
print(x.groupby(['sym','kind','dir']).agg(n=('ret','size'),win=('win','mean'),mean=('ret','mean'),sd=('ret','std')).round(4).to_string())
print(x.groupby('sym').agg(n=('ret','size'),win=('win','mean'),mean=('ret','mean'),med=('ret','median')).round(5));print(x.groupby('y').agg(n=('ret','size'),win=('win','mean'),mean=('ret','mean')).round(4).to_string())
import random
print(x.sample(22,random_state=2)[['date','dir','kind','entry','quote','open','h','l','close','title']].to_string(max_colwidth=95))
