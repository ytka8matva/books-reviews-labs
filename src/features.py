from src.config import *
import pyarrow.parquet as pq,pandas as pd,numpy as np
cols=['length','words','bang','question','positive','negative','kindle','series','year','month']
if __name__=='__main__':
 rng=np.random.default_rng(9)
 frames=[]
 for b in pq.ParquetFile(clean).iter_batches(columns=['book','score','date','text','votes','price']):
  d=b.filter(__import__('pyarrow').array(rng.random(b.num_rows)<0.012)).to_pandas()
  s=d.text.str.lower()
  d['length']=s.str.len()
  d['words']=s.str.count('[a-z]+')
  for k,p in zip(cols[2:8],['!',r'\?',r'\b(love|great|excellent|amazing|best|wonderful)\b',r'\b(bad|worst|boring|terrible|waste|poor)\b',r'\b(kindle|ebook|e-book)\b',r'\b(volume|series|trilogy)\b']):
   d[k]=s.str.count(p)
  d['year']=d.date.dt.year
  d['month']=d.date.dt.month
  frames.append(d)
 f=pd.concat(frames,ignore_index=True)
 f.to_parquet(features,compression='zstd')
 print(f.shape)
