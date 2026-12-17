import pandas as pd, pyarrow as pa,pyarrow.parquet as pq,json,sys
from src.config import *
for p in ['raw','interim','processed']: (root/p).mkdir(parents=True,exist_ok=True)
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Desktop/работа с датасетом/Books_rating.csv.zip'
seen=set()
n=bad=dup=0
missing=dict.fromkeys(names,0)
writer=None
for d in pd.read_csv(src,dtype='string[pyarrow]',chunksize=40000,names=names,header=0):
 n+=len(d)
 for k in names: missing[k]+=int(d[k].isna().sum())
 d.price=pd.to_numeric(d.price,errors='coerce').astype('float32')
 d.score=pd.to_numeric(d.score,errors='coerce')
 d.date=pd.to_datetime(pd.to_numeric(d.date,errors='coerce'),unit='s',errors='coerce')
 h=d['help'].str.split('/',expand=True)
 for i,k in enumerate(['yes','votes']): d[k]=pd.to_numeric(h[i],errors='coerce').fillna(-1).astype('int32')
 d=d.drop(columns='help').dropna(subset=['book','date','text','score'])
 d=d[d.score.isin(range(1,6)) & (d.yes>=0)&(d.votes>=d.yes)].copy()
 d.score=d.score.astype('int8')
 d.text=d.text.str.strip()
 d=d[d.text.str.len()>0].copy()
 bad=n-dup-len(seen)-len(d)
 hashes=pd.util.hash_pandas_object(d,index=False).tolist()
 mask=[x not in seen and not seen.add(x) for x in hashes]
 dup+=len(d)-sum(mask)
 d=d.loc[mask].copy()
 d['length']=d.text.str.len().astype('int32')
 d['group']=d.price.notna().map({True:'priced',False:'unknown'})
 t=pa.Table.from_pandas(d,preserve_index=False)
 if writer is None: writer=pq.ParquetWriter(clean,t.schema,compression='zstd')
 writer.write_table(t)
 if n%400000==0: print(n,flush=True)
writer.close()
json.dump(dict(n=n,bad=bad,dup=dup,kept=len(seen),missing=missing),open(root/'interim/audit.json','w'))
print(n,bad,dup,len(seen))
