from src.features import *
from src.charts import *
from sklearn.cluster import KMeans,DBSCAN
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from sklearn.feature_extraction.text import CountVectorizer,TfidfTransformer
d=pd.read_parquet(features)
r={}
for n in [1,2]:
 cv=CountVectorizer(stop_words='english',ngram_range=(n,n),min_df=20)
 m=cv.fit_transform(d.text)
 words=cv.get_feature_names_out()
 counts=m.sum(axis=0).A1
 r[str(n)]=[[words[i],int(counts[i])] for i in counts.argsort()[::-1][:30]]
 if n==1:
  tf=TfidfTransformer().fit_transform(m)
  r['tf']={str(k):words[np.asarray(tf[(d.score==k).to_numpy()].mean(axis=0)).ravel().argsort()[-5:][::-1]].tolist() for k in [1,3,5]}
  names=[w for w,c in r['1'][:5]]
  p=pd.DataFrame((m[:,[cv.vocabulary_[w] for w in names]]>0).toarray(),columns=names)
  p.groupby(d.year).mean().plot()
  save('lex','Доля отзывов со словом','Год','Доля')
f=d.sample(4500,random_state=9).copy()
x=StandardScaler().fit_transform(np.log1p(f[cols].astype(float)))
r['ks']=[]
for k in range(2,11):
 model=KMeans(k,n_init=10,random_state=9).fit(x)
 r['ks'].append([k,model.inertia_,silhouette_score(x,model.labels_,sample_size=1500,random_state=9)])
fig,ax=plt.subplots(1,2)
for i,label in enumerate(['Инерция','Силуэт']):
 ax[i].plot(range(2,11),np.array(r['ks'])[:,i+1],marker='o')
 ax[i].set_title(label)
save('elbow')
for eps in np.arange(.5,4,.2):
 labels=DBSCAN(eps=eps).fit_predict(x)
 if (labels<0).mean()<=.2:break
r['db']=[eps,(labels<0).mean(),len(set(labels)-{-1})]
k=max(r['ks'][:5],key=lambda t:t[2])[0]
f['cluster']=KMeans(k,n_init=10,random_state=9).fit_predict(x)
r['profile']=f.groupby('cluster').agg({'book':'size','length':'median','positive':'mean','negative':'mean','score':'mean'}).reset_index().values.tolist()
pca=PCA(2)
p=pca.fit_transform(x)
plt.scatter(*p.T,c=f.cluster,s=4,alpha=.5)
r['variance']=pca.explained_variance_ratio_.sum()
save('pca','Проекция кластеров','PC1','PC2')
dump('clusters',r)
