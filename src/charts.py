import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt,json
plt.rcParams.update({'figure.figsize':(8,3.2),'axes.spines.top':False,'axes.spines.right':False,'axes.prop_cycle':plt.cycler(color=['#126782','#ed8835','#519872','#903d66','#34386b'])})
def save(k,title='',x='',y=''):
 if title:plt.title(title,loc='left',weight='bold')
 if x:plt.xlabel(x)
 if y:plt.ylabel(y)
 plt.tight_layout()
 plt.savefig('figures/'+k+'.png',dpi=145,bbox_inches='tight')
 plt.close('all')
def dump(k,r):
 json.dump(r,open('figures/'+k+'.json','w',encoding='utf8'),ensure_ascii=False,default=lambda v:v.item() if hasattr(v,'item') else str(v),indent=1)
 print(k,'ok',flush=True)
