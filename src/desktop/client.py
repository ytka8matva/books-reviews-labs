import requests
from urllib.parse import quote
class ApiError(Exception):pass
class ApiClient:
 def __init__(self,url='http://127.0.0.1:8000'):self.url=url
 def call(self,path,data=None):
  try:
   r=requests.request('GET' if data is None else 'POST',self.url+path,json=data,timeout=8)
   result=r.json()
   if r.status_code==422:raise ApiError('Проверьте поле '+str(result['detail'][0]['loc'][-1]))
   if not r.ok:raise ApiError(str(result.get('detail','Ошибка сервиса')))
   return result
  except requests.RequestException as e:raise ApiError('Нет ответа от '+self.url+'. Команда запуска в README.') from e
 def health(self):return self.call('/health')
 def group_stats(self,g):return self.call('/groups/'+quote(g,safe='')+'/stats')
 def top_features(self):return self.call('/features/top?limit=5')
 def predict(self,d):return self.call('/predict',d)
