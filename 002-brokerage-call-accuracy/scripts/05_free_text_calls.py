"""Direction calls from free-form headlines ("Jefferies upgrades X to buy"). Mostly foreign houses, which rarely appear in the fixed-format series.
usage: 05_free_text_calls.py HEADLINEDIR PRICES REFDIR OUT.parquet"""
import sys,re,glob,gzip,json,importlib.util,os,pandas as pd,io,contextlib
src,px,ref,out=sys.argv[1:5];H=os.path.dirname(os.path.abspath(__file__))
def load(f,argv):
    s=importlib.util.spec_from_file_location('m',H+'/'+f);m=importlib.util.module_from_spec(s);sys.argv=argv;s.loader.exec_module(m);return m
A=open(H+'/03_parse_calls.py').read().split('rows=[]')[0].replace('src,out=sys.argv[1:3]','');g={};exec(A,g)
with contextlib.redirect_stdout(io.StringIO()): m=load('04_map_symbols.py',['x','x',px,ref,'x'])
BRX,clean=g['BRX'],g['clean']
GEN={'oil','coal','hotels','engineers','container','transport','ltd','life insurance','zee','minda','db','d b','bob','cub','star health','phoenix','prestige','hero','titan x','crompton x','arvind','energy exchange','power fin','stock','share','birla','welspun','reliance x','metropolis','nestl','fortis','gland','hotels','national fertilizers x'}
K={k for k in map(m.norm,m.M) if k and k not in GEN and len(k)>2}|{k for k in m.N if len(k.split())>1 and len(k)>9}
KX=re.compile(r'\b('+'|'.join(sorted(map(re.escape,K),key=len,reverse=True))+r')\b')
UP=r"buy|outperform|overweight|accumulate";DN=r"sell|underperform|underweight|reduce"
ACT=r"(upgrad\w*|downgrad\w*|initiat\w*|maintain\w*|retain\w*|reiterat\w*|remain\w*|keep\w*|has|gives?|rating|call|tag|says|recommend\w*|coverage)"
rows=[]
for fn in sorted(glob.glob(src+'/*.gz')):
    for l in gzip.open(fn,'rt'):
        o=json.loads(l);t=clean(o['title'])
        if 'hindi.' in o['url'] or 'mmb.' in o['url'] or len(t)>220: continue
        bs={k for k in BRX if BRX[k].search(t)}
        if len(bs)!=1 or 'market movers' in t.lower() or 'sensex today' in t.lower(): continue
        b=bs.pop();tl=t.lower()
        up=re.search(r"\b("+UP+r")\b",tl);dn=re.search(r"\b("+DN+r")\b",tl)
        if not (up or dn):
            up=re.search(r"\b(bullish on|upgrade[sd]?)\b",tl);dn=re.search(r"\b(bearish on|downgrade[sd]?)\b",tl)
            # an upgrade to neutral/hold is not a buy
            if re.search(r'neutral|hold|equal|neutral|target price cut',tl): continue
            strong=False
        else: strong=True
        if bool(up)==bool(dn): continue
        if strong and not re.search(r"\b"+ACT+r"\b|['‘’\"]("+UP+'|'+DN+")",tl): continue
        if re.search(r"\?|buys? |sells? (stake|shares|out)|bought|sold|block deal|nifty|sensex|promoter|stake|mutual fund|should you|expert|chart|technical|\bstocks\b.*\bstocks\b",tl) and not re.search(r"upgrad|downgrad|initiat|maintain|retain|reiterat|'buy'|‘buy’|\"buy\"",tl): continue
        tt=m.norm(BRX[b].sub(' ',t))
        ks=[k for k in KX.findall(tt)];S={m.fam(m.N[k])[0] for k in ks if k in m.N}
        fams=[]
        for s in S:
            if not any(s in f for f in fams): fams.append(m.fam(s))
        if len(fams)!=1: continue
        tg=re.search(r"target(?:\s*price)?(?: on [^,]{2,40}?)?\s*(?:of|at|to|:|is|raised to|cut to)?\s*"+g['NUM'],t,re.I)
        rows.append(dict(seen=o['seen'],url=o['url'],title=t,desc=clean(o.get('desc') or '')[:300],src='ET' if 'economictimes' in o['url'] else 'MC' if 'moneycontrol' in o['url'] else 'other',fmt='headline',rating='buy' if up else 'sell',name=ks[0],target=g['f'](tg[1]) if tg else None,broker=b,tail='',sym0=m.N[ks[0]],match=100))
x=pd.DataFrame(rows);x['seen']=pd.to_datetime(x.seen);x['ist']=x.seen.dt.tz_localize(None)+pd.Timedelta(hours=5.5)
def act(s,d):
    F=[z for z in m.fam(s) if m.rng.loc[z,'min']<=d and m.rng.loc[z,'max']>=d-pd.Timedelta(days=5)];return F[0] if F else None
x['sym']=[act(s,d) for s,d in zip(x.sym0,x.ist)]
x.to_parquet(out);print(len(x));print(x.broker.value_counts().head(30).to_string())
print(x[['title','broker','rating','sym','target']].sample(min(45,len(x)),random_state=3).to_string(max_colwidth=120,index=False))
