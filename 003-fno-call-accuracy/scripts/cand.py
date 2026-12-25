"""Pull derivative-call candidates out of the collected headlines. usage: cand.py HEADLINEDIR OUT.jsonl"""
import glob,gzip,json,re,sys,html
src,out=sys.argv[1:3]
A=re.compile(r"(bull|bear|call|put|calendar|ratio|diagonal|debit|credit)([ -]+(call|put|ratio|calendar))?[ -]+spread|spread strateg|short strangle|long strangle|strangle strat|straddle|iron condor|condor|butterfly strat|(call|put) butterfly|\bcollar\b.*(strateg|nifty)|f&o (strateg|quer|call|idea|recomm)|derivatives? (strateg|trade|call|idea)|options? (strateg|trade|trad\w+ strateg)|nandish|(call|put)s? options?\b|strike[- ](call|put|price)|\b\d{2,6} ?(ce|pe|call|put)s?\b|(buy|sell|short|long|accumulate)\b.{0,70}\b(futures?|fut)\b|\bfutures?\b.{0,60}(target|stop[- ]?loss)|futures? (trade|call)s?|nifty (bank )?(call|prediction|futures?)|bank nifty (call|prediction)|trading (ideas?|calls?|recommend).{0,40}(futures|broking|securities)",re.I)
N=re.compile(r"mcx|ncdex|crude|gold|silver|copper|zinc|lead fut|nickel|alumini?um|natural gas|cotton|soy|guar|mustard|castor|chana|turmeric|jeera|dhaniya|coriander|mentha|cardamom|rubber|wheat|corn|sugar fut|palm|cpo|commodity call|bitcoin|crypto|future (group|retail|consumer|lifestyle|enterprise|gen)|dow|nasdaq|s&p|butterfly gandhi|strangled|wall st|hindi|commodit|bond|chilli|brent|rupee|dollar|usd|day trading guide",re.I)
def c(t):
    t=html.unescape(html.unescape(t or '')).replace('\xa0',' ');t=re.sub(r'\s+',' ',t);t=re.sub(r'^Read more about .*? on Business Standard\. ?','',t)
    return re.sub(r'\s*[-|]\s*(The Economic Times|Moneycontrol.*|The Hindu BusinessLine|Mint)\s*$','',t).strip()
rows={}
for f in sorted(glob.glob(src+'/*.gz')):
    for l in gzip.open(f,'rt'):
        o=json.loads(l);t=c(o['title']);d=c(o['desc'])
        if 'hindi.' in o['url'] or N.search(t): continue
        if A.search(t) or (A.search(d) and re.search(r'nifty|f&o|spread|futures|trad|option|buy|sell|bull|bear|strateg',t,re.I)):
            k=(re.sub(r'\W','',t.lower()))
            if k not in rows or (d and not rows[k]['desc']): rows[k]=dict(seen=min(o['seen'],rows.get(k,o)['seen']),site=re.sub(r'https?://(www\.|m\.)?','',o['url']).split('/')[0],title=t,desc=d,url=o['url'])
R=sorted(rows.values(),key=lambda r:r['seen'])
with open(out,'w') as f:
    for r in R: f.write(json.dumps(r,ensure_ascii=False)+'\n')
import collections;print(len(R),collections.Counter(r['site'] for r in R).most_common(12))
