import pandas as pd,glob,pyarrow.parquet as pq
L=[pd.read_parquet(f,filters=[('ins','==','FUT')]) for f in sorted(glob.glob('fo/fo_*.parquet'))]
x=pd.concat(L);x['sym']=x.sym.astype(str);x=x.drop(columns=['ins','typ','strike']).sort_values(['sym','expiry','date']);x.to_parquet('fo/fut.parquet',index=False)
print(len(x),x.sym.nunique(),x.date.nunique());print(x[(x.sym=='NIFTY')].groupby('date').first().iloc[::200].to_string())
g=x.groupby(['sym','expiry']);r=x.o/g.settle.shift();print(x.assign(r=r)[(r<.8)|(r>1.25)][['date','sym','expiry','o','r']].drop_duplicates(['date','sym']).to_string())
last=x[x.date==x.expiry];print('expiry rows',len(last),(last.settle/last.c-1).abs().describe())
D=sorted(x.date.unique());s=pd.Series(D).diff().dt.days;print('gaps',[(str(D[i])[:10],s[i]) for i in s.index if s[i]>4])
