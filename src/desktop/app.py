from .client import ApiClient,ApiError
import tkinter as tk,json,threading,sys
from tkinter import ttk
if sys.platform=='win32':
 import ctypes
 ctypes.windll.user32.SetProcessDPIAware()
w=tk.Tk()
w.title('Books   /   Анализ отзывов')
w.configure(bg='#eef3f6',padx=24,pady=20)
api=ApiClient()
def label(s,i,j):
 tk.Label(w,text=s,bg='#eef3f6',fg='#18465b',font=('Segoe UI',11)).grid(row=i,column=j,sticky='w',pady=6)
tk.Label(w,text='Оценка книги',font=('Segoe UI',19,'bold'),bg='#eef3f6',fg='#113e52').grid(row=0,column=0,columnspan=3,sticky='w')
fields={}
for i,(k,title,v) in enumerate(zip('length words bang question positive negative kindle series year month'.split(),['Символы','Слова','Знаки !','Знаки ?','Позитивные слова','Негативные слова','Электронные издания','Серии','Год','Месяц'],[540,96,2,0,3,0,0,1,2011,5])):
 r,c=1+i%5,2*(i//5)
 label(title,r,c)
 e=ttk.Entry(w,width=12)
 e.insert(0,str(v));e.grid(row=r,column=c+1,padx=12)
 fields[k]=e
label('Группа (1–5)',6,0)
group=ttk.Entry(w,width=12);group.insert(0,'5');group.grid(row=6,column=1)
out=tk.Text(w,width=62,height=6,bg='#10384c',fg='white',font=('Consolas',11),padx=12,pady=12)
out.grid(row=8,column=0,columnspan=4,pady=12,sticky='ew')
status=ttk.Label(w,text='Готово');status.grid(row=9,column=0,columnspan=4,sticky='w')
def run(i):
 values={k:e.get() for k,e in fields.items()}
 g=group.get()
 btn[i].configure(state='disabled');status.configure(text='Запрос…')
 def finish(msg,state):
  out.delete('1.0','end');out.insert('end',msg)
  status.configure(text=state);btn[i].configure(state='normal')
  if '--capture' in sys.argv:w.after(800,capture)
 def task():
  try:
   res=[api.health,lambda:api.group_stats(g),api.top_features,lambda:api.predict(values)][i]()
   msg=json.dumps(res,ensure_ascii=False,indent=2)
   if i==3:msg=('Высокая оценка (4–5)' if res['high'] else 'Оценка 1–3')+'\n\nОценка модели для класса 4–5: '+format(res['probability'],'.1%')
   w.after(0,finish,msg,'Ответ получен')
  except ApiError as ex:w.after(0,finish,str(ex),'Ошибка')
 threading.Thread(target=task,daemon=True).start()
def capture():
 from PIL import ImageGrab
 x,y=w.winfo_rootx(),w.winfo_rooty()
 ImageGrab.grab((x,y,x+w.winfo_width(),y+w.winfo_height())).save('figures/window.png')
 w.destroy()
btn=[]
for i,s in enumerate(['Состояние','Группа','Признаки','Прогноз']):
 b=ttk.Button(w,text=s,command=lambda i=i:run(i))
 b.grid(row=7,column=i,pady=8,sticky='ew');btn.append(b)
if '--capture' in sys.argv:w.attributes('-topmost',True);w.after(600,lambda:run(3))
w.mainloop()

