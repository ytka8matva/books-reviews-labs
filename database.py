from src.config import *
import sqlite3,time,json,pyarrow.parquet as pq
db=root/'processed/books9.sqlite'
if db.exists(): raise SystemExit('Existing database: choose a fresh BOOK_DATA directory')
c=sqlite3.connect(':memory:')
c.execute('pragma foreign_keys=on')
c.executescript(Path('sql/schema_sqlite.sql').read_text(encoding='utf-8-sig'))
t=time.perf_counter()
for b in pq.ParquetFile(clean).iter_batches(columns=['book','title','date','score','length','votes','yes','price']):
 d=b.to_pandas()
 c.executemany('insert or ignore into books values(?,?)',d[['book','title']].drop_duplicates('book').fillna('').itertuples(index=False,name=None))
 d.date=d.date.dt.strftime('%Y-%m-%d')
 c.executemany('insert into reviews(book,published,score,length,votes,useful,price) values(?,?,?,?,?,?,?)',d.drop(columns='title').itertuples(index=False,name=None))
c.commit()
r={'load':time.perf_counter()-t,'count':c.execute('select count(*) from reviews join books on book=books.id').fetchone()[0],'groups':c.execute('select score,count(*) from reviews group by score').fetchall()}
for k in ['scan','indexed']:
 t=time.perf_counter()
 r['month']=c.execute("select count(*) from reviews where published between '2010-01-01' and '2010-01-31'").fetchone()[0]
 r[k]=time.perf_counter()-t
 if k=='scan': c.execute('create index idx_date on reviews(published)')
c.commit()
db.write_bytes(c.serialize())
json.dump(r,open('figures/library.json','w'))
print(r)


