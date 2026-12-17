from src.config import *
from src.eda import *
from src.charts import *
import pandas as pd, scipy.stats as st,timeit,itertools
from statsmodels.stats.multitest import multipletests
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import acf
d=pd.read_parquet(clean,columns=['date','length','score','price','votes','yes'])
x=d.length.to_numpy()
r=dict(json.load(open(root/'interim/audit.json')))
r['size']=clean.stat().st_size
r['stats']=[len(x),int(d.length.isna().sum()),*np.percentile(x,[0,25,50,75,100]),x.mean(),d.length.skew(),x.std()]
a,b=flags(x)
r['flags']=[a.sum(),b.sum(),(a&b).sum()]
r['groups']=aggregate(d).round(3).reset_index().values.tolist()
assert loop(x)==vector(x)
r['speed']=[np.median(timeit.repeat(lambda:f(x),number=1,repeat=3)) for f in (loop,vector)]
m=d[d.date.dt.year>=1995].resample('MS',on='date').length.agg(['size','median','mean'])
m.to_csv('figures/months.txt')
r['months']=[[str(i.date()),*row] for i,row in m.iloc[[0,1,len(m)//2,-3,-2,-1]].round(2).iterrows()]
g=[d.length[d.score==i].values for i in range(1,6)]
plt.hist(x,bins=60,range=(0,np.percentile(x,99)))
save('hist','Длина отзыва до 99-го процентиля','Символы','Отзывов')
plt.boxplot(g,showfliers=False)
save('box','Распределение длины по оценкам','Звёзды','Символы')
s=m['size']
s.plot()
save('series','Публикации по месяцам','Год','Отзывов')
plt.bar(range(1,6),[np.median(v) for v in g])
save('bar','Медианная длина','Звёзды','Символы')
pivot=d.groupby([d.date.dt.year,d.score]).length.median().unstack()
pivot.to_csv('figures/pivot.txt')
def heat(p,k,title):
 plt.imshow(p.T,aspect='auto',cmap='RdBu_r')
 plt.colorbar()
 plt.xticks(range(len(p)),p.index,rotation=60)
 plt.yticks(range(len(p.columns)),p.columns)
 save(k,title)
heat(pivot,'heat','Медиана длины по годам и оценкам')
plt.scatter(d.date[::300],x[::300],s=3,c=(a.astype(int)+b.astype(int))[::300],cmap='viridis')
save('out','Каждый 300-й отзыв • жёлтый — оба правила','Год','Символы')
dump('eda',r)
fig,ax=plt.subplots(1,2)
for i,v in enumerate([x,np.log1p(x)]):
 ax[i].hist(v,bins=70)
 ax[i].set_title(['Символы','ln(1 + длина)'][i])
save('log')
rng=np.random.default_rng(9)
def boot(v):
 # Exact order statistics for odd sample sizes, upper median otherwise
 n=len(v); return np.sort(v)[np.minimum(n-1,(rng.beta(n//2+1,n-n//2,5000)*n).astype(int))]
p=[st.mannwhitneyu(u,v).pvalue for u,v in itertools.combinations(g,2)]
tab=pd.crosstab(d.price.notna(),d.score>=4)
z=dict(ci=np.percentile(boot(x),[2.5,97.5]).tolist(),diff=np.percentile(boot(g[0])-boot(g[4]),[2.5,97.5]).tolist(),p=[p[3],st.kruskal(*g).pvalue,st.chi2_contingency(tab)[1]],pairs=multipletests(p,method='holm')[0].sum(),rates=(100*tab[True]/tab.sum(axis=1)).tolist())
q=d.drop(columns='date')
delta=q.corr()-q.corr('spearman')
heat(delta,'corr','Пирсон минус Спирмен')
i,j=np.unravel_index(abs(delta.values).argmax(),delta.shape)
z['rho']=q.corr('spearman').loc['length','votes']
z['corr']=[q.columns[i],q.columns[j],q.corr().iloc[i,j],q.corr('spearman').iloc[i,j]]
def effect(v):return v.length[v.price.notna()].mean()-v.length[v.price.isna()].mean()
z['sim']=[effect(d)]+[effect(v) for _,v in d.groupby('score')]
plt.bar(['Все','1','2','3','4','5'],z['sim'])
plt.axhline(0,color='black',lw=.8)
save('sim','Средняя длина с ценой минус длина без цены','Оценка','Символы')
s=s.iloc[1:-1]
pd.DataFrame({'Ряд':s,'Среднее 6':s.rolling(6).mean(),'Экспоненциальное':s.ewm(span=6).mean()}).plot()
save('smooth','Сглаживание месячных объёмов','Год','Отзывов')
dec=seasonal_decompose(s,period=12)
dec.plot()
save('dec')
res=dec.resid.dropna()
ac=acf((s-dec.trend).dropna(),nlags=24)
plt.bar(range(1,25),ac[1:])
save('acf','Автокорреляция без тренда','Лаг, мес.','ACF')
z['time']=[str(s.index[0].date()),str(s.index[-1].date()),len(s),int((s==0).sum()),int((abs(res)>3*res.std()).sum()),str(dec.trend.diff().abs().idxmax().date()),ac[12]]
w=d.groupby([pd.Grouper(key='date',freq='MS'), 'score']).size().unstack().fillna(0).loc[s.index.intersection(d.date.dt.to_period('M').dt.to_timestamp().unique())]
(w/w.mean()*100).plot()
save('indices','100 = средний месяц каждой группы','Год','Индекс')
train,y=s.iloc[:-12],s.iloc[-12:]
s.tail(36).plot(label='Факт')
z['forecast']=[]
for label,v in [('Последний',train.iloc[-1]),('Среднее',train.mean()),('Сезонный',train.tail(12).values)]:
 e=abs(y-v)
 z['forecast'].append([label,e.mean(),100*(e/y).mean() if y.min()>0 else '—'])
 plt.plot(y.index,np.broadcast_to(v,12),label=label)
plt.legend()
save('pred','Прогноз на 12 месяцев','Год','Отзывов')
dump('stats',z)

