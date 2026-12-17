import csv,zipfile,io,random,sys
from pathlib import Path
csv.field_size_limit(10000000)
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Desktop/работа с датасетом/Books_rating.csv.zip'
rng=random.Random(9)
with zipfile.ZipFile(src) as z,z.open('Books_rating.csv') as f,open('data/raw/sample.csv','w',encoding='utf8',newline='') as out:
 rows=csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',newline=''))
 w=csv.writer(out)
 w.writerow(next(rows))
 k=0
 for n,row in enumerate(rows,1):
  if rng.random()<0.01:
   w.writerow(row)
   k+=1
 print(n,k)
 Path('data/count.txt').write_text(f'{n} {k}')
