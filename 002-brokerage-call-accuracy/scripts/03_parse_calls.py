"""Turn headlines into structured calls. usage: 03_parse_calls.py HEADLINEDIR OUT.parquet"""
import sys,glob,gzip,json,re,html,pandas as pd
src,out=sys.argv[1:3]
BR={ # canonical name: pattern
'Jefferies':r'jeff?eries','CLSA':r'clsa','Nomura':r'nomura','UBS':r'\bubs\b','Citi':r'\bciti(group|bank)?\b','Goldman Sachs':r'goldman( sachs)?','Morgan Stanley':r'morgan stanley','Macquarie':r'macquarie',
'JPMorgan':r'jp ?morgan|\bjpm\b','BofA':r'bofa(ml| securities)?|bank of america','HSBC':r'hsbc','Credit Suisse':r'credit suisse','Bernstein':r'bernstein','Investec':r'investec','Deutsche Bank':r'deutsche( bank)?','Daiwa':r'daiwa',
'Motilal Oswal':r'motilal( oswal)?|mofsl','ICICI Direct':r'icici ?direct','ICICI Securities':r'icici sec(urities)?|\bi-sec\b','HDFC Securities':r'hdfc sec(urities)?','Kotak':r'kotak (institutional( equities)?|securities|equities)','Axis Securities':r'axis (securities|direct)','Axis Capital':r'axis capital',
'Prabhudas Lilladher':r'prabhudas( lilladher| liladhar)?|pl capital|prabhudas lilladher','Sharekhan':r'share ?khan','Geojit':r'geojit','Anand Rathi':r'anand rathi','Emkay':r'emkay','Nuvama / Edelweiss':r'nuvama|edelweiss','JM Financial':r'jm financial','Yes Securities':r'yes sec(urities)?','Centrum':r'centrum','Dolat Capital':r'dolat','Nirmal Bang':r'nirmal bang',
'Religare':r'religare','SMC Global':r'\bsmc\b','LKP Securities':r'\blkp\b','Khambatta':r'khambatta','KRChoksey':r'kr ?choksey|krchoksey','Angel One':r'angel (one|broking)','IDBI Capital':r'idbi capital','Phillip Capital':r'phil?lip ?capital','Elara':r'elara','Ambit':r'ambit','Antique':r'antique','Asit C Mehta':r'asit c','BP Wealth':r'bp wealth','Reliance Securities':r'reliance securities','Arihant Capital':r'arihant','East India Securities':r'east india sec','Hem Securities':r'hem sec','CD Equisearch':r'cd equisearch','Keynote':r'keynote','IIFL':r'\biifl\b','Systematix':r'systematix','Choice':r'choice( broking| institutional| equity)','Equirus':r'equirus','InCred':r'incred','Monarch Networth':r'monarch','Sushil Finance':r'sushil','Way2Wealth':r'way2wealth','DAM Capital':r'dam capital','B&K Securities':r'b&k|batlivala','SBI Securities':r'sbi ?(cap )?securities|sbicap','Ventura':r'ventura','Mirae / Sharekhan':r'mirae','GEPL':r'gepl','Karvy':r'karvy','Nalanda':r'nalanda','Bonanza':r'bonanza','Deven Choksey':r'deven choksey'}
BRX={k:re.compile(v,re.I) for k,v in BR.items()}
def broker(s):
    for k in ['ICICI Direct']+list(BRX):
        if BRX[k].search(s): return k
RAT=r"(buy|strong buy|sell|strong sell|hold|accumulate|add|reduce|neutral|overweight|underweight|equal[- ]?weight|outperform|underperform|market ?perform|sector perform|subscribe|long|short|under review|not rated|trading buy|book profits?|upgrade to buy)"
NUM=r"(?:rs\.?|re\.?|inr|₹|`)\s*\.?\s*([\d,]+(?:\.\d+)?)"
P1=re.compile(r"\b"+RAT+r"(?: on| in| rating on| call on)?\s+(.+?)\s*[;:,.\-–]?\s*(?:with |for )?(?:a |the )?(?:price )?target(?:\s*price)?\s*(?:of|at|:|is)?\s*"+NUM+r"\s*(?:/-|\.0)?\s*[:;,\-–]?\s*(.*)$",re.I)
VERB=r"(maintains?|maintained|retains?|retained|reiterates?|reiterated|has|gives?|given|keeps?|kept|initiates?|initiated|recommends?|recommended|upgrades?|upgraded|downgrades?|downgraded|puts?|assigns?|assigned|raises?|cuts?|stays?|sees?|is|says?|starts?|resumes?)"
P3=re.compile(NUM)
def clean(t):
    t=html.unescape(html.unescape(t)).replace('\xa0',' ').replace('&nbsp;',' ')
    t=re.sub(r'nbsp',' ',t);t=re.sub(r'\s*[-|]\s*(The Economic Times|Moneycontrol.*|Mint|BusinessToday).*$','',t);return re.sub(r'\s+',' ',t).strip()
def f(x):
    try:
        if re.fullmatch(r'\d{1,3}\.\d{3}',x): x=x.replace('.','')   # "Rs 13.800" is a typo for 13,800
        return float(x.replace(',',''))
    except: return None
rows=[];st=dict(rows=0,p1=0,nob=0)
for fn in sorted(glob.glob(src+'/*.gz')):
    for l in gzip.open(fn,'rt'):
        o=json.loads(l);st['rows']+=1
        t=clean(o['title']);d=clean(o.get('desc') or '');u=o['url']
        if 'hindi.' in u or 'mmb.' in u: continue
        s='ET' if 'economictimes' in u else 'MC' if 'moneycontrol' in u else 'other'
        base=dict(seen=o['seen'],url=u,title=t,src=s,desc=d[:300])
        m=P1.search(t)
        if m:
            st['p1']+=1;tail=m[4];b=broker(tail) if tail else None
            person=False
            if b is None: b=broker(t[:m.start()])
            if b is None and tail: person=True
            rows.append(dict(base,fmt='std',rating=m[1].lower(),name=m[2],target=f(m[3]),broker=b,tail=tail));continue
        # "<broker> <verb> <rating> on <stock>, target price Rs N" in title, else a one-broker, one-target sentence in the description
        for where,x in (('title',t),('desc',d)):
            if where=='desc' and not re.search('target',d,re.I): continue
            bs={k for k in BRX if BRX[k].search(x)};ns=P3.findall(x)
            tm=re.search(r"target(?:\s*price)?(?: on [^,]{2,40}?)?\s*(?:of|at|to|:|is|raised to|cut to|from "+NUM+r" to)?\s*"+NUM,x,re.I)
            r=re.search(r"['\"‘’“”]?"+RAT+r"['\"‘’“”]?\s*(?:rating|call|tag|stance|recommendation)?\s*(?:on|for)\s+(?:the )?(.+?)(?:,| with| and| at | after| stock|;|:|\.|'|’| shares?| from| as |$)",x,re.I)
            r2=re.search(r"(?:upgrades?|downgrades?|upgraded|downgraded)\s+(?:the )?(.+?)\s+(?:stock )?(?:rating )?to\s+['\"‘’“”]?"+RAT,x,re.I)
            if len(bs)==1 and tm and (r or r2):
                nm,rt=(r2[1],r2[2]) if r2 else (r[2],r[1])
                rows.append(dict(base,fmt='free_'+where,rating=rt.lower(),name=nm,target=f(tm[2]),broker=bs.pop(),tail=''));break
x=pd.DataFrame(rows);x['seen']=pd.to_datetime(x.seen);x.to_parquet(out)
print(st,len(x));print(x.groupby(['fmt','src']).size());print(x.broker.isna().mean())
if __name__=='__main__' and len(sys.argv)>3:
    print(x[x.broker.isna()]['tail'].value_counts().head(60).to_string());print(x.broker.value_counts().to_string())
    print(x[x.fmt!='std'][['title','broker','rating','name','target','fmt']].sample(25,random_state=1).to_string())
