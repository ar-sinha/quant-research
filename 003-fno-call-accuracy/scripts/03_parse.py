"""Headlines -> multi-day F&O calls (auto draft). usage: 03_parse.py cand.jsonl draft.tsv intraday.jsonl"""
import json,re,sys
sys.path.insert(0,'scripts')
from names import find
R=[json.loads(l) for l in open(sys.argv[1])]
INTRA=re.compile(r"nifty ?(50)?.{0,3}(call|prediction|outlook)\b|nifty.s (prediction|outlook)|bank nifty.{0,4}(call|prediction|outlook)|nifty 50 \w+ futures \(|^.{0,3}[–—-] ?\w+ \d+, 20\d\d:",re.I)
DROP=re.compile(r"query|tracker|mastering|short take|in the money|live updates|share market live|lot size|sebi|rollover|roll-?over|should i|\bban\b|f&o manual|insights?|cues|adjustment|trade at|trades? at|premium$|what is the|gurus?peak|short call:|exercise|learn|tech view|basics|determining|position sizing|how to (read|manage|do|hedge)|what to expect|here's what changed|stocks? to (buy|watch)( or sell)? (today|on)|trading guide|freak|broker.s call|stt |panorama|gift nifty",re.I)
ST=[('calendar',r'calendar|diagonal'),('condor',r'condor'),('short strangle',r'short(ing)? (an? )?(\w+ )?strangle|sell.{0,20}strangle'),('long strangle',r'strangle'),('short straddle',r'short straddle|sell.{0,20}straddle'),('long straddle',r'straddle'),('iron butterfly',r'iron (butter)?fly'),('put butterfly',r'put (ladder |ratio )?(butterfly|ladder)|put.{0,15}butterfly'),('call butterfly',r'butterfly'),
('ratio',r'ratio|ladder'),('bull put spread',r'bull[ -]+put'),('bear call spread',r'bear[ -]+call'),('bull spread',r'bull|call spread'),('bear spread',r'bear|put spread'),('collar',r'collar'),('covered call',r'covered call'),
('short put',r'put writing|(sell|short|writ)\w*.{0,30}\bput'),('short call',r'(sell|short|writ)\w*.{0,30}\bcall'),('long put',r'\bput\b'),('long call',r'\bcalls?\b(?! for)'),('short future',r'\b(sell|short)\b'),('long future',r'\b(buy|long|bullish)\b')]
def struct(t):
    for n,r in ST:
        if re.search(r,t,re.I): return n
def house(r):
    t=r['title']+' '+r['desc'];u=r['url'];s=r['site']
    m=[(r'nandish|hdfc sec|vinay rajani','HDFC Securities'),(r'shubham agarwal|quantsapp','Quantsapp (Shubham Agarwal)'),(r'icici ?direct|icici sec','ICICI Direct / Securities'),(r'axis sec','Axis Securities'),(r'motilal|taparia|chandan','Motilal Oswal'),(r'religare','Religare'),(r'sbi sec|sudeep shah','SBI Securities'),(r'iifl','IIFL'),(r'lkp|rupak de','LKP Securities'),(r'kotak sec','Kotak Securities'),(r'angel','Angel One'),(r'shrey jain|sas online','SAS Online (Shrey Jain)'),(r'jay thakkar|sharekhan','Jay Thakkar'),(r'5paisa|ruchit','5paisa'),(r'nuvama|edelweiss','Nuvama')]
    for a,b in m:
        if re.search(a,t+' '+u.replace('-',' '),re.I): return b
    if 'businessline' in s: return 'BusinessLine'
    if re.search(r'(f&o|options?) radar',r['title'],re.I): return 'ET F&O Radar'
    if re.search(r'option strategy',r['title'],re.I) and 'moneycontrol' in s: return 'Moneycontrol Option Strategy'
    return '?'+('MC' if 'moneycontrol' in s else 'ET' if 'economictimes' in s else s[:8])
KEEP=re.compile(r"spread|strangle|straddle|condor|butterfly|collar|strateg|\b(call|put)s?\b|(buy|sell|short|long).*(futures?|\bfut\b)|futures.*(buy|sell|target)|trading ideas by|nandish|radar|ladder",re.I)
n=0
with open(sys.argv[2],'w') as f,open(sys.argv[3],'w') as g:
    for r in R:
        t=r['title']
        if INTRA.search(t) and 'businessline' in r['site']: g.write(json.dumps(r,ensure_ascii=False)+'\n');continue
        if DROP.search(t) or not KEEP.search(t): continue
        h=house(r);s=find(t) or []
        if h[0]=='?' and not (s or re.search('spread|strangle|straddle|condor|butterfly',t,re.I)): continue
        syms=s or find(r['desc'])[:1]
        txt=t+' || '+r['desc'][:330];st=struct(t) or struct(r['desc'][:300]) or ''
        k=re.findall(r"₹?\s?((?:\d{1,2},)?\d{2,6}(?:\.\d+)?)[- ]?(?:strike[- ]?)?(?:\w+[- ](?:expiry )?)?(ce|pe|calls?|puts?)\b",txt,re.I)
        n+=1;f.write('\t'.join([str(n),r['seen'][:16],h,'/'.join('|'.join(x) for x in syms),st,';'.join(a.replace(',','')+b[0].upper() for a,b in k),txt.replace('\t',' '),r['url']])+'\n')
print(n)
