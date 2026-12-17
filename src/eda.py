import numpy as np
def aggregate(d):
 return d.groupby('score').length.agg(['size','median','mean',lambda x:x.isna().mean()])
def flags(x):
 a,b=np.quantile(x,[.25,.75])
 return (x<a-1.5*(b-a))|(x>b+1.5*(b-a)),abs(x-x.mean())>3*x.std()
def loop(x):return sum(int(i) for i in x)/len(x)
def vector(x):return np.mean(x)
