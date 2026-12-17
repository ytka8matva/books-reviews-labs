from src.config import *
import psycopg2,psycopg2.extras,sqlite3,csv,io,time,pandas as pd
from src.charts import *
d=pd.read_parquet(features,columns=['book','date','score','length','votes','price'])
# recover title and helpful votes from identical random sample
import pyarrow.parquet as pq,numpy as np
rng=np.random.default_rng(9)
rows=[]
for b in pq.ParquetFile(clean).iter_batches(columns=['book','title','yes']):
 rows.append(b.to_pandas().loc[rng.random(b.num_rows)<.012])
aux=pd.concat(rows,ignore_index=True)
assert (aux.book==d.book).all()
d['yes']=aux.yes
d.date=d.date.dt.strftime('%Y-%m-%d')
books=list(aux[['book','title']].drop_duplicates('book').fillna('').itertuples(index=False,name=None))
reviews=list(d[['book','date','score','length','votes','yes','price']].astype(object).where(lambda x:x.notna(),None).itertuples(index=False,name=None))
tables=[('books(id,title)',books),('reviews(book,published,score,length,votes,useful,price)',reviews)]
r=[]
for mode in ['SQLite','INSERT','COPY']:
 pg=mode!='SQLite'
 con=psycopg2.connect(os.environ['BOOK_DSN']) if pg else sqlite3.connect(':memory:')
 cur=con.cursor()
 sql=Path('sql/schema_'+('postgres' if pg else 'sqlite')+'.sql').read_text(encoding='utf-8-sig')
 if pg:
  cur.execute('CREATE TEMP TABLE probe(x int)')
  cur.execute(sql.replace('CREATE TABLE','CREATE TEMP TABLE'))
 else:cur.executescript('PRAGMA foreign_keys=ON;'+sql)
 t=time.perf_counter()
 for target,data in tables:
  q='insert into '+target+' values '
  if mode=='COPY':
   buf=io.StringIO()
   csv.writer(buf,lineterminator='\n').writerows(data)
   buf.seek(0)
   cur.copy_expert('COPY '+target+' FROM STDIN WITH CSV',buf)
  elif pg:psycopg2.extras.execute_values(cur,q+'%s',data,page_size=1000)
  else:cur.executemany(q+'('+','.join('?'*len(data[0]))+')',data)
 con.commit()
 row=[mode,time.perf_counter()-t]
 cur.execute('select count(*) from reviews')
 row.append(cur.fetchone()[0])
 for index in [False,True]:
  if index:cur.execute('create index idxdate on reviews(published)')
  t=time.perf_counter()
  cur.execute("select count(*) from reviews where published between '2010-01-01' and '2010-01-31'")
  count=cur.fetchone()[0]
  row.append((time.perf_counter()-t)*1000)
 row.append(count)
 r.append(row)
 con.close()
plt.bar([i[0] for i in r],[i[1] for i in r])
save('database','Загрузка 36 068 строк','Способ','Секунды')
dump('compare',r)
