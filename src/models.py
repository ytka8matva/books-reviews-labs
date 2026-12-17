from src.features import *
from src.charts import *
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.dummy import DummyRegressor,DummyClassifier
from sklearn.linear_model import Ridge,LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor,RandomForestClassifier
from sklearn.metrics import mean_absolute_error,f1_score,confusion_matrix
from sklearn.inspection import permutation_importance
import joblib
d=pd.read_parquet(features)
X=d[cols].astype(float)
i,j=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=9).split(X,groups=d.book))
a,b=X.iloc[i],X.iloc[j]
r=dict(n=len(d),train=len(i),test=len(j),scores=[],depth=[])
imp={}
for name,y,models,metric,scoring in [
 ('regressor',d.score,[DummyRegressor(strategy='median'),Ridge(),RandomForestRegressor(n_estimators=60,min_samples_leaf=15,random_state=9)],mean_absolute_error,'neg_mean_absolute_error'),
 ('classifier',(d.score>=4).astype(int),[DummyClassifier(strategy='most_frequent'),LogisticRegression(class_weight='balanced'),RandomForestClassifier(n_estimators=80,min_samples_leaf=10,class_weight='balanced',random_state=9)],lambda t,p:f1_score(t,p,average='macro'),'f1_macro')]:
 u,v=y.iloc[i],y.iloc[j]
 best=-1e9
 for model in models:
  pipe=make_pipeline(StandardScaler(),model).fit(a,u)
  pred=pipe.predict(b)
  score=metric(v,pred)
  r['scores'].append([name,type(model).__name__,metric(u,pipe.predict(a)),score])
  value=-score if name=='regressor' else score
  if value>best:
   best=value
   winner=pipe
 r[name]=type(winner[-1]).__name__
 joblib.dump(winner,'models/'+name+'.joblib',compress=3)
 if name=='classifier':r['matrix']=confusion_matrix(v,winner.predict(b)).tolist()
 z=permutation_importance(winner,b,v,scoring=scoring,n_repeats=3,random_state=9,max_samples=2500)
 imp[name]=dict(sorted(zip(cols,z.importances_mean),key=lambda p:-p[1]))
for depth in [1,2,4,8,16,None]:
 tree=DecisionTreeClassifier(max_depth=depth,random_state=9).fit(a,u)
 r['depth'].append([str(depth),metric(u,tree.predict(a)),metric(v,tree.predict(b))])
pd.DataFrame(r['depth'],columns=['Глубина','Обучение','Тест']).set_index('Глубина').plot(marker='o')
save('depth','Глубина дерева и F1 macro')
pd.Series(imp['classifier']).sort_values().plot.barh()
save('imp','Потеря F1 macro при перестановке')
json.dump(imp,open('models/importance.json','w'))
r['importance']=list(imp['classifier'].items())
dump('models',r)
