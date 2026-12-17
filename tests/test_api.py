import pytest
from fastapi.testclient import TestClient
from src.api.main import app,service
row=dict(length=540,words=96,bang=2,question=0,positive=3,negative=0,kindle=0,series=1,year=2011,month=5)
@pytest.fixture(scope='module')
def client():
 with TestClient(app) as c:yield c
def test_health(client):assert client.get('/health').json()['model_loaded']
def test_group_stats(client):assert client.get('/groups/5/stats').json()['count']>0
def test_group_unknown(client):assert client.get('/groups/9/stats').status_code==404
def test_top_limit(client):
 assert len(client.get('/features/top?limit=5').json())==5
 assert client.get('/features/top?limit=0').status_code==422
def test_predict_ok(client):assert 0<=client.post('/predict',json=row).json()['probability']<=1
def test_predict_invalid(client):assert client.post('/predict',json=dict(row,month=13)).status_code==422
def test_predict_no_model(client,monkeypatch):
 monkeypatch.setattr(service,'model',None)
 assert client.post('/predict',json=row).status_code==503
