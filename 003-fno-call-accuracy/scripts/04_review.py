"""Apply the hand review to the auto draft. usage: 04_review.py draft.tsv calls.csv
Every draft row was read; rows that are news, education, cash-market tips, same-day trades or give no direction are dropped."""
import sys,re,pandas as pd
sys.path.insert(0,'scripts')
D={}
for l in open(sys.argv[1]):
    n,d,h,s,st,k,t,u=l.rstrip('\n').split('\t');ti,_,de=t.partition(' || ')
    D[int(n)]=dict(id=int(n),seen=d,house=h,syms=s.split('/') if s else [],struct=st,strikes=k,title=ti,desc=de,url=u)
drop=set(map(int,"""160 167 168 171 173 186 191 213 222 224 23 264 272 285 289 351 35 367 385 390 417 471 543 646 682 725 821 824 827 829 843 857 845 891 920 922 925 232 391 393
116 118 55 62 65 72 84 93 204 207 575 724 830 832 860 862 873 897 16 18 29 36 40 45 46
198 441 473 787 379 893 908 898 427 452 770 410 597 916 751 784 788 574 582 562 778 911
378 416 429 435 454 618 663 675 708 754 759 800 813 818 839 902
104 148 150 180 183 187 189 195 201 208 83 87 99""".split()))
KEEPQ={51:('MC',"BANKNIFTY",'call butterfly'),53:('MC','NIFTY','bear spread'),54:('MC','NIFTY','bear spread'),59:('MC','NIFTY','condor'),63:('MC','NIFTY','bear call spread'),73:('MC','NIFTY','condor'),82:('MC','BANKNIFTY','put butterfly'),86:('MC','NIFTY','condor'),107:('MC','BANKNIFTY','bull put spread'),121:('MC','BANKNIFTY','bear spread'),136:('MC','NIFTY','put butterfly'),
92:('ET','RELIANCE','calendar'),91:('ET','NIFTY','bull spread'),129:('ET','NIFTY','put butterfly'),143:('ET','NIFTY','bull spread'),146:('ET','RELIANCE','bull spread'),151:('ET','BANKNIFTY','bull spread'),308:('ET','NIFTY','bull spread'),313:('ET','NIFTY','ratio'),316:('ET','BANKNIFTY','short strangle'),318:('ET','BANKNIFTY','short straddle'),327:('ET','SUNPHARMA','bull spread'),330:('ET','NIFTY','long straddle'),340:('ET','NIFTY','long straddle'),346:('ET','NIFTY','long straddle'),377:('ET','NIFTY','bear spread'),424:('ET','NIFTY','bull spread'),438:('ET','NIFTY','bear spread'),923:('ET','KOTAKBANK','bull spread'),
388:('Other','SBIN','long call'),403:('MC','CIPLA','condor'),411:('MC','ACC','bull spread'),481:('MCO','GRANULES','bull spread'),487:('MC','NIFTY','put butterfly'),506:('MC','COALINDIA','condor'),547:('Other','NIFTY','iron butterfly'),548:('MC','NIFTY','condor'),560:('MC','BANKNIFTY','bull spread'),563:('MC','NIFTY','bear spread'),581:('MC','ICICIBANK','condor'),175:('Religare','MOTHERSON|MOTHERSUMI','short future'),911:('Quantsapp (Shubham Agarwal)','NIFTY','long straddle')}
HN={'MC':'Moneycontrol, other columns','ET':'Economic Times, other columns','MCO':'Moneycontrol Option Strategy','Other':'Other'}
FIX={ # id:(symbol or None, structure or None, strikes or None)
172:(None,'short call',None),178:(None,'short call',None),203:(None,None,None),321:(None,'bear spread','2500P;2450P'),324:(None,'short strangle',None),397:(None,'long put','435P'),419:(None,'bull spread',None),544:('NIFTYNXT50','long call',''),859:('NIFTYNXT50','long future',None),600:('MIDCPNIFTY','long strangle',None),840:('HAL','long call',None),888:('HYUNDAI','short future',None),890:('LICI','long future',None),927:('ENRIN','long put',None),66:('NTPC','bull spread',None),783:('ANGELONE','long call','2350C'),870:('ANGELONE','short future',None),
420:(None,'calendar put',None),246:(None,'calendar put',None),320:(None,'calendar put',''),572:(None,'calendar put',''),931:(None,'calendar put',None),94:(None,'calendar put',None),
154:(None,'bull spread',None),161:(None,'bull spread',None),212:(None,'bull spread',None),216:(None,'bull spread',None),226:(None,'bull spread',None),234:(None,'bull spread',None),267:(None,'bull spread',None),239:('PFC','bull spread',None),247:(None,'long put','1020P'),284:(None,'long put','85P'),287:('KOTAKBANK','bear spread','1780P;1760P'),302:('INFY',None,None),333:(None,'bull spread','310C;330C'),337:('SBIN','long call',None),344:(None,'bull spread',None),370:('POWERGRID',None,None),375:('SBIN','long put',None),913:(['NIFTY','BANDHANBNK'],'bear spread',None),
323:('BANKNIFTY','bear spread','39000P;38500P'),799:('TCS','iron butterfly',None),528:(None,'bull spread',None),716:(None,'iron butterfly',None),358:('NIFTY','long strangle',None),637:(None,'long future',None),655:(['RELIANCE','GUJGASLTD'],'long future',None),660:(['GODREJCP','ICICIBANK'],'long future',None),431:('NIFTY','bear spread',None),
480:(None,'long call','212.5C'),484:(None,'long call','230C'),485:(None,'bull spread',''),489:(None,'long call','9100C'),502:(None,'bull spread',''),512:(None,'long call',None),518:(None,'bull spread',None),522:('NIFTY','bear spread',None),525:(None,'long call','230C'),531:(None,'bull spread',''),532:(None,'long call',None),536:(None,'bull spread',None),539:(None,'bull spread',None),545:(None,'long call',None),557:(None,'long call',None),571:('TCS','ratio',None),589:(None,'long call',None),617:(None,'long call',None),628:('OFSS','bull spread',None),599:('MPHASIS','bull spread',None),493:('NIFTY','bear spread',None),554:('NIFTY','bull spread',None),
566:('NIFTY','bull spread',None),577:('NIFTY','bull spread',None),595:('NIFTY','bull spread',None),630:('NIFTY','bull spread',None),588:(None,'bull spread',None),596:(None,'bull spread',None),552:(None,'bull spread',None),585:(None,'bull spread',None),546:(None,'long call',None),601:(None,'bull spread',None),603:(None,'bear spread',''),640:(None,'short strangle',None),665:(None,'bull spread',None),686:('NIFTY','bull spread',None),688:('NIFTY','bull spread',None),691:('NIFTY','condor',None),768:('NIFTY','bull spread',None),673:(None,'bear spread',None),707:(None,None,'24000C;23000P'),790:(None,None,''),523:(None,'long straddle',None)}
DIR={'bull spread':1,'bull put spread':1,'long call':1,'long future':1,'short put':1,'call butterfly':1,'calendar':1,'covered call':1,'ratio':1,'bear spread':-1,'bear call spread':-1,'long put':-1,'short future':-1,'put butterfly':-1,'calendar put':-1,'short call':0,'short strangle':0,'short straddle':0,'condor':0,'iron butterfly':0,'long strangle':2,'long straddle':2}
out=[]
def add(r,sym,st,k,h):
    r=dict(r);r.update(sym=sym,struct=st,strikes=k,house=h,dir=DIR[st]);r.pop('syms');out.append(r)
for i,r in D.items():
    if r['house'][0]=='?' or i in KEEPQ:
        if i not in KEEPQ: continue
        h,s,st=KEEPQ[i];add(r,s,st,'19600C;19800C' if i==424 else '',HN.get(h,h));continue
    if i in drop: continue
    h=r['house']
    if i in(783,870): h='BusinessLine'
    if re.search(r'radar',r['title'],re.I): h='ET F&O Radar'
    elif re.search(r'option strategy',r['title'],re.I) and 'moneycontrol' in r['url']: h='Moneycontrol Option Strategy'
    if i in(910,921):
        add(r,'MIDCPNIFTY' if i==910 else 'BANKNIFTY','bear spread','',h);add(r,'CANBK','bull spread','',h);continue
    s,st,k=FIX.get(i,(None,None,None))
    sy=s if isinstance(s,list) else [s] if s else r['syms']
    if len(sy)>1 and not isinstance(s,list): sy=[x for x in sy if x!='HDFC'] if h=='HDFC Securities' else sy
    st=st or r['struct'];k=r['strikes'] if k is None else k
    if not sy or not st: print('UNRESOLVED',i,sy,st,r['title']);continue
    if i in(60,): pass
    if h=='HDFC Securities' or not re.search(r'long future|short future|bull spread',st): sy=sy[:1] if i not in(913,) else sy
    for x in sy: add(r,x,st,k,h)
x=pd.DataFrame(out)
x['ist']=pd.to_datetime(x.seen)+pd.Timedelta(hours=5.5)
x=x.sort_values('ist');n0=len(x)
x['key']=x.house+x.sym+x.dir.astype(str);g=x.groupby('key').ist.diff();x=x[~(g<pd.Timedelta(days=3))]
x.drop(columns=['key','seen']).to_csv(sys.argv[2],index=False)
print(n0,'after removing repeats within 3 days',len(x));print(x[x.ist>'2020-04-13'].groupby(['house','dir']).size().unstack(fill_value=0).to_string());print(x.struct.value_counts().to_dict())
