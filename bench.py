from src.charts import *
import polars as pl,pandas as pd,numpy as np,psutil,time,threading,platform
from pathlib import Path
src=Path('data/raw/sample.csv')
d=pd.read_csv(src,dtype={'Id':str})
r=dict(machine=[platform.python_version(),platform.processor(),psutil.virtual_memory().total/1e9,pd.__version__,pl.__version__,np.__version__],formats=[],ops=[],mem=[])
def run(fn):
 t=time.perf_counter()
 fn()
 return time.perf_counter()-t
def med(fn):return np.median([run(fn) for _ in range(3)])
for name in ['csv','parquet','feather','pickle']:
 p=Path('data/interim/test.'+name)
 write=getattr(d,'to_'+name)
 read=getattr(pd,'read_'+name)
 w=med(lambda:write(p,index=False) if name=='csv' else write(p))
 r['formats'].append([name,p.stat().st_size/1e6,w,med(lambda:read(p))])
p=Path('data/interim/test.parquet')
r['three']=med(lambda:pd.read_parquet(p,columns=['Id','Price','review/score']))
a='review/score'
b='Price'
t=d.copy()
t[a]=t[a].astype('int8')
t[b]=t[b].astype('float32')
t['review/time']=pd.to_datetime(t['review/time'],unit='s')
for k in t.select_dtypes(include=['str','object']).columns:t[k]=t[k].astype('string[pyarrow]')
for k in d:r['mem'].append([k,str(t[k].dtype),d[k].memory_usage(deep=True)/1e6,t[k].memory_usage(deep=True)/1e6])
f=pl.read_parquet(p)
ref=pd.DataFrame({a:range(1,6),'label':list('ABCDE')})
ref[a]=ref[a].astype(float)
ref2=pl.from_pandas(ref)
proc=psutil.Process()
def measure(fn):
 stop=threading.Event()
 rss=[proc.memory_info().rss]
 def poll():
  while not stop.wait(.001):rss.append(proc.memory_info().rss)
 th=threading.Thread(target=poll,daemon=True);th.start()
 try:sec=med(fn)
 finally:stop.set();th.join()
 return [sec,max(rss)/1e6]
for k,l,h in [('Чтение',lambda:pd.read_parquet(p),lambda:pl.read_parquet(p)),('Фильтр',lambda:d[d[a]>=4],lambda:f.filter(pl.col(a)>=4)),('Медиана',lambda:d.groupby(a)[b].median(),lambda:f.group_by(a).agg(pl.col(b).median())),('Сортировка',lambda:d.sort_values(a),lambda:f.sort(a)),('Соединение',lambda:d.merge(ref,on=a),lambda:f.join(ref2,on=a))]:
 r['ops'].append([k,*measure(l),*measure(h)])
r['lazy']=measure(lambda:pl.scan_parquet(p).group_by(a).agg(pl.col(b).median()).collect())
for key,idx in [('formats',[1]),('mem',[2,3]),('ops',[1,3])]:
 z=pd.DataFrame(r[key]).set_index(0)
 z.loc[:,idx].set_axis({'formats':['МБ'],'mem':['До, МБ','После, МБ'],'ops':['pandas, с','polars, с']}[key],axis=1).plot.barh()
 save(key)
dump('bench',r)

