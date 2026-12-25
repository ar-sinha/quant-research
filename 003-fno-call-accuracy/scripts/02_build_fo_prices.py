"""Convert NSE F&O bhavcopy ZIPs (old and UDiFF formats) to one parquet per year. usage: 02_build_fo_prices.py DATADIR OUTDIR [PROCS]
Keeps contracts that traded that day. contracts = lots traded (UDiFF volume is in units, so divided by lot size)."""
import sys,glob,os,io,zipfile,re,datetime as dt,pandas as pd,concurrent.futures as cf
src,out=sys.argv[1:3];P=int(sys.argv[3]) if len(sys.argv)>3 else 3
MON={m:i+1 for i,m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def rd(f):
    b=os.path.basename(f)
    try:
        z=zipfile.ZipFile(f);x=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),low_memory=False);x.columns=[c.strip() for c in x.columns]
        m=re.match(r'fo(\d\d)([A-Z]{3})(\d{4})',b)
        if m:
            d=dt.date(int(m[3]),MON[m[2]],int(m[1]))
            r=pd.DataFrame(dict(sym=x.SYMBOL,ins=x.INSTRUMENT.str[:3],expiry=pd.to_datetime(x.EXPIRY_DT,format='%d-%b-%Y'),strike=x.STRIKE_PR,typ=x.OPTION_TYP,o=x.OPEN,h=x.HIGH,l=x.LOW,c=x.CLOSE,settle=x.SETTLE_PR,vol=x.CONTRACTS,oi=x.OPEN_INT,und=float('nan'),lot=float('nan')))
            td=pd.to_datetime(x.TIMESTAMP,format='%d-%b-%Y').iloc[0].date()
        else:
            d=dt.datetime.strptime(re.search(r'_(\d{8})_F',b)[1],'%Y%m%d').date()
            r=pd.DataFrame(dict(sym=x.TckrSymb,ins=x.FinInstrmTp.map({'IDF':'FUT','STF':'FUT','IDO':'OPT','STO':'OPT'}),expiry=pd.to_datetime(x.XpryDt),strike=x.StrkPric.fillna(0),typ=x.OptnTp.fillna('XX'),o=x.OpnPric,h=x.HghPric,l=x.LwPric,c=x.ClsPric,settle=x.SttlmPric,vol=x.TtlTradgVol/x.NewBrdLotQty,oi=x.OpnIntrst,und=x.UndrlygPric,lot=x.NewBrdLotQty))
            td=pd.to_datetime(x.TradDt).iloc[0].date()
        if td!=d: return b,'misdated',None
        r=r[r.vol>0].copy();r.insert(0,'date',pd.Timestamp(d));r['sym']=r.sym.astype(str).str.strip();return b,'ok',r
    except Exception as e: return b,repr(e),None
if __name__=='__main__':
    for y in sorted(os.listdir(src)):
        fs=sorted(glob.glob(f'{src}/{y}/*/*.zip'))
        if not fs or os.path.exists(f'{out}/fo_{y}.parquet'): continue
        with cf.ProcessPoolExecutor(P) as ex: R=list(ex.map(rd,fs,chunksize=4))
        print(y,len(fs),'bad',[(b,s) for b,s,r in R if s!='ok'],flush=True)
        d=pd.concat([r for b,s,r in R if r is not None]);
        for c in('sym','ins','typ'): d[c]=d[c].astype('category')
        d.sort_values(['sym','date']).to_parquet(f'{out}/fo_{y}.parquet',index=False,row_group_size=200000);print(y,len(d),d.date.nunique(),d.date.min(),d.date.max(),flush=True)
