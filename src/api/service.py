from src.config import *
import json,joblib,pandas as pd
from fastapi import HTTPException
model=None
def load():
 global model,groups,top
 p=Path('models/classifier.joblib')
 model=joblib.load(p) if p.exists() else None
 groups={}
 if features.exists():
  d=pd.read_parquet(features,columns=['score','length'])
  groups={str(k):dict(count=len(g),median_length=float(g.length.median()),mean_length=float(g.length.mean())) for k,g in d.groupby('score')}
 f=Path('models/importance.json')
 top=json.loads(f.read_text())['classifier'] if f.exists() else {}
def stats(name):
 if name not in groups:raise HTTPException(404,'Группа не найдена. Укажите оценку от 1 до 5.')
 return groups[name]
def predict(row):
 if model is None:raise HTTPException(503,'Модель не загружена. Выполните python -m src.models')
 x=pd.DataFrame([row])[model.feature_names_in_]
 return dict(high=bool(model.predict(x)[0]),probability=float(model.predict_proba(x)[0,1]))
