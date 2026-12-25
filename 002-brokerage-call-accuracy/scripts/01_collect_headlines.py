"""Collect Indian brokerage-call headlines from the GDELT Article List (open data, https://www.gdeltproject.org/about.html#termsofuse).
usage: 01_collect_headlines.py START END OUTDIR [PROCS]   (YYYYMMDD; one gzip JSONL per day, resumable)
Reads the GCS bucket that serves data.gdeltproject.org. Files cluster in minutes 1-5 after each quarter hour.
Scans 03:00-18:59 UTC (08:30-00:30 IST), Monday to Saturday."""
import sys,os,re,json,datetime as d,multiprocessing as mp,concurrent.futures as cf
import urllib3
from isal import igzip as gzip
B="https://storage.googleapis.com/data.gdeltproject.org/gdeltv3/gal/%s.gal.json.gz"
DOM=re.compile(rb'economictimes\.indiatimes\.com|moneycontrol\.com/news|livemint\.com|business-standard\.com|businesstoday\.in|financialexpress\.com|ndtvprofit\.com|bqprime\.com|bloombergquint\.com|cnbctv18\.com|zeebiz\.com|thehindubusinessline\.com')
KW=re.compile(r'target|\b(buy|sell|hold|accumulate|reduce|neutral|overweight|underweight|outperform|underperform|upgrade|downgrade|initiat)',re.I)
LIT=[b'economictimes.indiatimes.com',b'moneycontrol.com/news',b'livemint.com',b'business-standard.com',b'businesstoday.in',b'financialexpress.com',b'ndtvprofit.com',b'bqprime.com',b'bloombergquint.com',b'cnbctv18.com',b'zeebiz.com',b'thehindubusinessline.com']
def lines(raw):
    got=set()
    for lit in LIT:                      # literal search is far quicker than one alternation regex
        p=raw.find(lit)
        while p>=0:
            i=raw.rfind(b'\n',0,p)+1;j=raw.find(b'\n',p);j=len(raw) if j<0 else j
            if i not in got: got.add(i);yield raw[i:j]
            p=raw.find(lit,j)
pool=None
def get(ts):
    err=None
    for _ in range(4):
        try:
            r=pool.request('GET',B%ts,timeout=60,retries=False)
            if r.status==404: return ts,None
            if r.status==200: return ts,r.data
            err=r.status
        except Exception as e: err=repr(e)
    return ts,err
def day(a):
    global pool
    day,out=a
    fn=f'{out}/{day}.jsonl.gz'
    if os.path.exists(fn): return day,-1,0,0
    if pool is None: pool=urllib3.PoolManager(maxsize=12,cert_reqs='CERT_REQUIRED',ca_certs=os.environ.get('SSL_CERT_FILE')) if not os.environ.get('HTTPS_PROXY') else urllib3.ProxyManager(os.environ['HTTPS_PROXY'],maxsize=12,ca_certs=os.environ.get('SSL_CERT_FILE'))
    s=d.datetime.strptime(day,'%Y%m%d')
    L=[(s+d.timedelta(minutes=i)).strftime('%Y%m%d%H%M%S') for i in range(180,19*60) if i%15 in (1,2,3,4,5)]
    seen={};n=0;bad=0
    with cf.ThreadPoolExecutor(10) as ex:
        for ts,b in ex.map(get,L):
            if b is None: continue
            if not isinstance(b,bytes): bad+=1;print('ERR',ts,b,flush=True);continue
            try: raw=gzip.decompress(b)
            except Exception as e: bad+=1;print('GZ',ts,e,flush=True);continue
            n+=1
            for l in lines(raw):
                try:o=json.loads(l)
                except Exception: continue
                u=o.get('url','');t=o.get('title','')
                if u in seen or not DOM.search(u.encode()): continue
                if KW.search(t) or KW.search(u): seen[u]={'seen':o.get('date'),'url':u,'title':t,'desc':o.get('desc','')}
    if bad==0:
        with gzip.open(fn+'.tmp','wt') as f:
            for v in seen.values(): f.write(json.dumps(v)+'\n')
        os.rename(fn+'.tmp',fn)
    return day,n,len(seen),bad
if __name__=='__main__':
    a,b,out=sys.argv[1:4];P=int(sys.argv[4]) if len(sys.argv)>4 else 4
    a=d.datetime.strptime(a,'%Y%m%d');b=d.datetime.strptime(b,'%Y%m%d')
    D=[(a+d.timedelta(k)) for k in range((b-a).days+1)]
    D=[(x.strftime('%Y%m%d'),out) for x in D if x.weekday()<6]
    with mp.Pool(P) as p:
        for r in p.imap_unordered(day,D): print(*r,flush=True)
