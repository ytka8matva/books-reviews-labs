import os
from pathlib import Path
root=Path(os.getenv('BOOK_DATA','data'))
clean=root/'processed/clean.parquet'
features=root/'processed/features.parquet'
names=['book','title','price','user','profile','help','score','date','summary','text']
