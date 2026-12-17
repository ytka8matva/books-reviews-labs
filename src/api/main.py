from contextlib import asynccontextmanager
from fastapi import FastAPI,Query
from pydantic import BaseModel,Field,ConfigDict
from . import service
@asynccontextmanager
async def lifespan(app):
 service.load()
 yield
app=FastAPI(title='Books • Review Analytics',lifespan=lifespan)
class Review(BaseModel):
 model_config=ConfigDict(extra='forbid')
 length:int=Field(ge=1,le=1000000)
 words:int=Field(ge=0,le=1000000)
 bang:int=Field(ge=0,le=1000000)
 question:int=Field(ge=0,le=1000000)
 positive:int=Field(ge=0,le=1000000)
 negative:int=Field(ge=0,le=1000000)
 kindle:int=Field(ge=0,le=1000000)
 series:int=Field(ge=0,le=1000000)
 year:int=Field(ge=1995,le=2013)
 month:int=Field(ge=1,le=12)
class Health(BaseModel):
 model_loaded:bool
 groups:int
class Stats(BaseModel):
 count:int
 median_length:float
 mean_length:float
class Prediction(BaseModel):
 high:bool
 probability:float
@app.get('/health')
def health()->Health:return Health(model_loaded=service.model is not None,groups=len(service.groups))
@app.get('/groups/{name}/stats')
def group(name:str)->Stats:return Stats(**service.stats(name))
@app.get('/features/top')
def top(limit:int=Query(10,ge=1,le=10))->dict[str,float]:return dict(list(service.top.items())[:limit])
@app.post('/predict')
def predict(row:Review)->Prediction:return Prediction(**service.predict(row.model_dump()))
