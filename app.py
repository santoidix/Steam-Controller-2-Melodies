import os,pathlib,queue,subprocess,sys,tempfile,threading,tkinter as tk,winsound
from tkinter import ttk,filedialog,messagebox
import backend
import setup_dialog

class App:
 def __init__(self,root,auto_prepare=True):
  self.root=root;self.q=queue.Queue();self.busy=False;self.samples=None;self.raw_samples=None;self.image=None;self.path=None;self.total=0;self.changing=False
  self.lang='ru';self.tipwindow=None
  self.operation_lock=threading.Lock();self.closed=False;self.checking=False;self.last_connection=None;self.recovery_state='waiting';self.installing=False
  root.title('SC2 Melodies 0.3.0 - 6AE90BC5');root.geometry('540x810');root.minsize(520,790);root.configure(bg='#171d25')
  style=ttk.Style();style.theme_use('clam')
  style.configure('.',background='#171d25',foreground='#dce5ee',font=('Segoe UI',10))
  style.configure('TFrame',background='#171d25')
  style.configure('TLabel',background='#171d25',foreground='#dce5ee')
  style.configure('Sub.TLabel',foreground='#9aabba',font=('Segoe UI',9))
  style.configure('TButton',font=('Segoe UI Symbol',15),padding=(14,8),background='#283c50',foreground='#c7e5f5',borderwidth=0,lightcolor='#283c50',darkcolor='#283c50',focuscolor='#66c0f4')
  style.map('TButton',background=[('disabled','#202c39'),('active','#355774')],foreground=[('disabled','#697f92'),('active','#ffffff')])
  style.configure('Go.TButton',background='#1a9fff',foreground='#ffffff',font=('Segoe UI Symbol',18),padding=(16,11))
  style.map('Go.TButton',background=[('disabled','#23445d'),('active','#36b0ff')],foreground=[('disabled','#7ba1bc')])
  style.layout('TRadiobutton',[('Radiobutton.padding',{'sticky':'nswe','children':[('Radiobutton.focus',{'sticky':'nswe','children':[('Radiobutton.label',{'sticky':'nswe'})]})]})])
  style.configure('TRadiobutton',background='#223344',foreground='#91a8ba',font=('Segoe UI Symbol',17),padding=(28,11),anchor='center',focuscolor='#66c0f4')
  style.map('TRadiobutton',background=[('disabled','#202c39'),('selected','#245574'),('active','#2e455b')],foreground=[('disabled','#697f92'),('selected','#8ed8ff'),('active','#ffffff')])
  style.configure('TProgressbar',background='#1a9fff',troughcolor='#263545',borderwidth=0,thickness=5,lightcolor='#1a9fff',darkcolor='#1a9fff')
  style.configure('TScale',background='#66c0f4',troughcolor='#263545',bordercolor='#171d25',lightcolor='#66c0f4',darkcolor='#66c0f4')
  style.map('TScale',background=[('disabled','#4b6275'),('active','#9edcff')])
  style.configure('TSpinbox',fieldbackground='#101923',background='#283c50',foreground='#dce5ee',arrowcolor='#66c0f4',bordercolor='#344b5e',lightcolor='#344b5e',darkcolor='#344b5e',padding=5)
  style.configure('TEntry',fieldbackground='#101923',foreground='#dce5ee',insertcolor='#dce5ee',bordercolor='#344b5e',padding=5)
  style.map('TSpinbox',fieldbackground=[('disabled','#1b2733')],foreground=[('disabled','#697f92')],arrowcolor=[('disabled','#4b6275')])
  frame=ttk.Frame(root,padding=25);frame.pack(fill='both',expand=True)
  head=ttk.Frame(frame);head.pack(fill='x',pady=(0,18))
  ttk.Label(head,text='SC2',font=('Segoe UI',24,'bold'),foreground='#f2f5f8').pack(side='left')
  ttk.Label(head,text='  MELODIES',font=('Segoe UI',11,'bold'),foreground='#66c0f4').pack(side='left')
  self.language=ttk.Button(head,text='RU / EN',command=self.switch_language,width=7);self.language.configure(style='Lang.TButton');style.configure('Lang.TButton',font=('Segoe UI',9),padding=8);self.language.pack(side='right')
  self.tip(self.language,'Язык подсказок и сообщений','Language for tips and messages')
  self.settings=ttk.Button(head,text='⚙',width=3,style='Lang.TButton',command=lambda:self.open_settings())
  self.settings.pack(side='right',padx=(0,8));self.tip(self.settings,'Настройка файлов Steam и FFmpeg','Steam firmware and FFmpeg setup')
  targetrow=ttk.Frame(frame);targetrow.pack(fill='x',pady=(0,16))
  self.target=tk.StringVar(value='Включения')
  self.targetbox=ttk.Radiobutton(targetrow,text='⏻  ON',variable=self.target,value='Включения');self.targetbox.pack(side='left',fill='x',expand=True)
  self.offbox=ttk.Radiobutton(targetrow,text='⏻  OFF',variable=self.target,value='Выключения');self.offbox.pack(side='right',fill='x',expand=True,padx=(8,0))
  self.tip(self.targetbox,'Мелодия включения','Power-on melody');self.tip(self.offbox,'Мелодия выключения','Power-off melody')
  self.pick=tk.Button(frame,text='＋  ♫\nMP3 · WAV · FLAC · M4A',command=self.choose,bg='#1b2838',fg='#66c0f4',activebackground='#263c52',activeforeground='#b8e5ff',disabledforeground='#61788c',font=('Segoe UI Symbol',16),relief='flat',bd=0,highlightthickness=1,highlightbackground='#344b5e',highlightcolor='#66c0f4',cursor='hand2',height=2,wraplength=450)
  self.pick.pack(fill='x');self.tip(self.pick,'Выбрать аудиофайл','Choose an audio file')
  self.detail=ttk.Label(frame,text='≤ 3.00 s',style='Sub.TLabel');self.detail.pack(anchor='w',pady=(9,12))
  self.timeline=tk.Canvas(frame,height=34,bg='#171d25',highlightthickness=0);self.timeline.pack(fill='x',pady=(0,8));self.timeline.bind('<Configure>',lambda e:self.draw_timeline())
  self.startvar=tk.DoubleVar(value=0);self.lengthvar=tk.DoubleVar(value=3)
  self.range_label=ttk.Label(frame,text='00:00.00 → 00:03.00',font=('Segoe UI',11));self.range_label.pack(anchor='center',pady=(0,9))
  self.tip(self.timeline,'Выбранный фрагмент внутри аудиофайла','Selected clip within the audio file')
  startrow=ttk.Frame(frame);startrow.pack(fill='x',pady=2)
  ttk.Label(startrow,text='↦',font=('Segoe UI Symbol',17),width=3).pack(side='left')
  self.startscale=ttk.Scale(startrow,from_=0,to=1,variable=self.startvar,command=self.trim_changed,state='disabled');self.startscale.pack(side='left',fill='x',expand=True,padx=6)
  self.startentry=ttk.Spinbox(startrow,from_=0,to=1,increment=.01,textvariable=self.startvar,width=8,command=self.trim_changed,state='disabled');self.startentry.pack(side='right')
  self.tip(self.startscale,'Начало фрагмента, секунды','Clip start, seconds');self.tip(self.startentry,'Начало фрагмента, секунды','Clip start, seconds')
  lenrow=ttk.Frame(frame);lenrow.pack(fill='x',pady=2)
  ttk.Label(lenrow,text='↔',font=('Segoe UI Symbol',17),width=3).pack(side='left')
  self.lengthscale=ttk.Scale(lenrow,from_=.01,to=3,variable=self.lengthvar,command=self.trim_changed,state='disabled');self.lengthscale.pack(side='left',fill='x',expand=True,padx=6)
  self.lengthentry=ttk.Spinbox(lenrow,from_=.01,to=3,increment=.01,textvariable=self.lengthvar,width=8,command=self.trim_changed,state='disabled');self.lengthentry.pack(side='right')
  self.tip(self.lengthscale,'Длина фрагмента: максимум 3 секунды','Clip length: maximum 3 seconds');self.tip(self.lengthentry,'Длина фрагмента: максимум 3 секунды','Clip length: maximum 3 seconds')
  for entry in (self.startentry,self.lengthentry):
   entry.bind('<KeyRelease>',self.trim_changed);entry.bind('<FocusOut>',self.trim_changed)
  self.volume=tk.StringVar(value='max')
  self.volume_names={'max':('Макс.','Max'), 'high':('Громко','Loud'), 'medium':('Средне','Medium'), 'quiet':('Тихо','Quiet')}
  self.volume_bars={'max':'▂▄▆█','high':'▂▄▆','medium':'▂▄','quiet':'▂'}
  self.volume_label=ttk.Label(frame,text='Громкость обеих мелодий',style='Sub.TLabel');self.volume_label.pack(anchor='w',pady=(12,6))
  volume_row=ttk.Frame(frame);volume_row.pack(fill='x')
  style.configure('Volume.TRadiobutton',font=('Segoe UI',10),padding=(5,5),anchor='center')
  self.volume_buttons={}
  for index,(level,names) in enumerate(self.volume_names.items()):
   volume_row.columnconfigure(index,weight=1,uniform='volume')
   button=ttk.Radiobutton(volume_row,text=self.volume_bars[level]+'\n'+names[0],variable=self.volume,value=level,style='Volume.TRadiobutton',command=self.volume_changed)
   button.grid(row=0,column=index,sticky='ew',padx=(0 if index==0 else 4,0))
   self.volume_buttons[level]=button
   self.tip(button,names[0]+' — для обеих пользовательских мелодий',names[1]+' — applies to both custom melodies')
  row=ttk.Frame(frame);row.pack(fill='x',pady=(12,13))
  self.apply=ttk.Button(row,text='✂',command=self.apply_trim,state='disabled');self.apply.pack(side='left',fill='x',expand=True)
  self.preview=ttk.Button(row,text='▶',command=self.listen,state='disabled');self.preview.pack(side='left',fill='x',expand=True,padx=8)
  self.detect=ttk.Button(row,text='↻ USB',command=self.detect_device);self.detect.pack(side='left',fill='x',expand=True)
  self.tip(self.apply,'Применить обрезку и выровнять громкость','Apply trim and balance loudness');self.tip(self.preview,'Прослушать выбранный фрагмент','Listen to the selected clip');self.tip(self.detect,'Проверить подключение контроллера','Check controller connection')
  self.go=ttk.Button(frame,text='↓  USB',style='Go.TButton',command=lambda:self.start_install(False),state='disabled');self.go.pack(fill='x');self.tip(self.go,'Установить мелодию на контроллер','Install melody on controller')
  self.bar=ttk.Progressbar(frame,maximum=100,mode='determinate');self.bar.pack(fill='x',pady=(14,9))
  foot=ttk.Frame(frame);foot.pack(fill='x')
  self.status=ttk.Label(foot,text='♫  →  ✂  →  ▶  →  USB',style='Sub.TLabel',wraplength=370);self.status.pack(side='left',fill='x',expand=True)
  self.restore=ttk.Button(foot,text='↶',command=lambda:self.start_install(True),width=3);self.restore.pack(side='right');self.tip(self.restore,'Вернуть обе штатные мелодии','Restore both original melodies')
  self.recovery_status=ttk.Label(frame,text='',style='Sub.TLabel',wraplength=470);self.recovery_status.pack(anchor='w',pady=(8,0));self.update_recovery_status()
  self.controls=[self.pick,self.preview,self.detect,self.go,self.restore,self.startscale,self.startentry,self.lengthscale,self.lengthentry,self.apply,self.targetbox,self.offbox,self.language,self.settings]+list(self.volume_buttons.values())
  root.protocol('WM_DELETE_WINDOW',self.close);root.after(80,self.pump);root.after(10,self.dark_titlebar)
  if auto_prepare:root.after(600,self.watch_connection)
 def dark_titlebar(self):
  if sys.platform!='win32':return
  try:
   import ctypes
   user32=ctypes.windll.user32
   user32.GetParent.argtypes=[ctypes.c_void_p];user32.GetParent.restype=ctypes.c_void_p
   handle=user32.GetParent(self.root.winfo_id())
   enabled=ctypes.c_int(1)
   ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(handle),20,ctypes.byref(enabled),ctypes.sizeof(enabled))
  except (AttributeError,OSError):pass
 def t(self,ru,en):return ru if self.lang=='ru' else en
 def open_settings(self,need_audio=True):
  if self.busy:return False
  result=setup_dialog.show(self.root,self.t,need_audio)
  self.last_connection=None
  return result
 def update_recovery_status(self):
  labels={'waiting':('Копия заводской прошивки: ожидает USB','Factory firmware copy: waiting for USB'),
          'ready':('✓ Заводская прошивка сохранена из Steam / файла','✓ Factory firmware preserved from Steam / file'),
          'missing':('Копия прошивки не готова · ↻ USB или ⚙','Recovery copy not ready · ↻ USB or ⚙')}
  self.recovery_status.configure(text=self.t(*labels[self.recovery_state]))
 def watch_connection(self):
  if self.closed:return
  if not self.busy and not self.checking:
   self.checking=True
   def check():
    acquired=self.operation_lock.acquire(blocking=False)
    try:
     if not acquired:return
     key=backend.connection_key()
     if key==self.last_connection:return
     self.last_connection=key
     if not any(key):self.q.put(('recovery',('waiting',None)));return
     try:
      backend.prepare_connected_recovery();self.q.put(('recovery',('ready',None)))
     except Exception as exc:self.q.put(('recovery',('missing',str(exc))))
    except Exception:
     self.last_connection=None
    finally:
     if acquired:self.operation_lock.release()
     self.checking=False
   threading.Thread(target=check,daemon=True).start()
  self.root.after(3000,self.watch_connection)
 def switch_language(self):
  self.lang='en' if self.lang=='ru' else 'ru';self.status.configure(text='♫  →  ✂  →  ▶  →  USB')
  self.volume_label.configure(text=self.t('Громкость обеих мелодий','Volume for both melodies'))
  for level,button in self.volume_buttons.items():
   button.configure(text=self.volume_bars[level]+'\n'+self.t(*self.volume_names[level]))
  self.update_recovery_status()
 def volume_changed(self):
  if self.busy:return
  winsound.PlaySound(None,0)
  self.samples=None;self.raw_samples=None;self.image=None
  self.go.configure(state='disabled');self.preview.configure(state='disabled')
  if self.path and self.total:self.apply_trim()

 def tip(self,widget,ru,en):
  def show(event):
   if self.tipwindow:self.tipwindow.destroy()
   self.tipwindow=tk.Toplevel(self.root);self.tipwindow.wm_overrideredirect(True);self.tipwindow.wm_geometry(f'+{widget.winfo_rootx()}+{widget.winfo_rooty()+widget.winfo_height()+5}')
   tk.Label(self.tipwindow,text=self.t(ru,en),bg='#0e1720',fg='#dce5ee',font=('Segoe UI',9),padx=10,pady=7).pack()
  def hide(event):
   if self.tipwindow:self.tipwindow.destroy();self.tipwindow=None
  widget.bind('<Enter>',show);widget.bind('<Leave>',hide);widget.bind('<ButtonPress>',hide,add='+')
 def draw_timeline(self):
  if not hasattr(self,'startvar'):return
  self.timeline.delete('all');width=max(100,self.timeline.winfo_width());left=8;right=width-8
  self.timeline.create_line(left,17,right,17,fill='#263545',width=9,capstyle='round')
  if self.total:
   try:start=self.startvar.get();length=self.lengthvar.get()
   except tk.TclError:return
   x1=left+(right-left)*start/self.total;x2=left+(right-left)*min(self.total,start+length)/self.total
   self.timeline.create_line(x1,17,max(x1+3,x2),17,fill='#66c0f4',width=9,capstyle='round')
   for x in (x1,x2):self.timeline.create_oval(x-4,9,x+4,25,fill='#dce5ee',outline='#66c0f4',width=2)
 def setbusy(self,value):
  self.busy=value
  for w in self.controls:w.configure(state='disabled' if value else 'normal')
  if not value:
   self.targetbox.configure(state="normal");self.offbox.configure(state="normal")
   self.go.configure(state='normal' if self.raw_samples else 'disabled');self.preview.configure(state='normal' if self.samples else 'disabled')
   for w in (self.startscale,self.startentry,self.lengthscale,self.lengthentry,self.apply):w.configure(state='normal' if self.total else 'disabled')
 def run(self,fn):
  self.setbusy(True)
  def work():
   try:
    with self.operation_lock:fn()
   except backend.DeviceCompatibilityError as e:self.q.put(('preflight_error',str(e)))
   except Exception as e:self.q.put(('error',str(e)))
   finally:self.q.put(('idle',None))
  threading.Thread(target=work,daemon=False).start()
 def progress(self,value,text):self.q.put(('progress',(value,text)))
 def setup_progress(self,value,text):self.q.put(('setup_progress',(value,text)))
 def choose(self):
  if self.busy:return
  path=filedialog.askopenfilename(title=self.t('Мелодия до 3 секунд','Audio clip · up to 3 seconds'),filetypes=[(self.t('Аудиофайлы','Audio files'),'*.mp3 *.wav *.flac *.m4a *.ogg *.aac *.wma'),(self.t('Все файлы','All files'),'*.*')])
  if not path:return
  self.samples=None;self.raw_samples=None;self.image=None;self.path=path;self.total=0;self.bar['value']=0;self.status.configure(text=self.t('Подготовка обработки звука…','Preparing audio support…'))
  def task():
   backend.ensure_audio(self.setup_progress)
   self.q.put(('loaded',(path,backend.duration(path))))
  self.run(task)
 def trim_changed(self,*args):
  if self.changing or not self.total:return
  try:
   start=max(0,min(float(self.startvar.get()),max(0,self.total-.01)))
   length=max(.01,min(float(self.lengthvar.get()),3,self.total-start))
  except (ValueError,tk.TclError):
   self.samples=None;self.raw_samples=None;self.image=None;self.go.configure(state='disabled');self.preview.configure(state='disabled');return
  self.changing=True
  self.startvar.set(round(start,3));self.lengthvar.set(round(length,3));self.changing=False
  self.range_label.configure(text=f'{start:.2f} → {start+length:.2f}   ·   {length:.2f} / 3.00 s');self.draw_timeline()
  self.samples=None;self.raw_samples=None;self.image=None;self.go.configure(state='disabled');self.preview.configure(state='disabled')
  self.status.configure(text=self.t('Нажмите «Применить обрезку», затем прослушайте фрагмент.','✂ → ▶'))
 def apply_trim(self):
  if not self.path or self.busy:return
  try:start=float(self.startvar.get());length=float(self.lengthvar.get())
  except (ValueError,tk.TclError):messagebox.showerror(self.t('Время фрагмента','Clip time'),self.t('Введите время в секундах.','Enter time in seconds.'));return
  if start<0 or length<=0 or length>3 or start>=self.total:
   messagebox.showerror(self.t('Время фрагмента','Clip time'),self.t('Выберите начало внутри файла и длину от 0 до 3 секунд.','Choose a start within the file and a length up to 3 seconds.'));return
  self.status.configure(text=self.t('Подготавливаю выбранный фрагмент…','Preparing clip…'));self.bar['value']=0
  path=self.path;volume=self.volume.get()
  def task():
   raw=backend.convert(path,start,length)
   samples=backend.balanced(raw,volume=volume);image=None
   self.q.put(('file',(path,samples,image,raw)))
  self.run(task)
 def listen(self):
  def task():
   p=backend.state_dir()/'preview.wav'
   subprocess.run([backend.ffmpeg(),'-hide_banner','-loglevel','error','-y','-f','mulaw','-ar','8000','-ac','1','-i','pipe:0',str(p)],input=self.samples,capture_output=True,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   winsound.PlaySound(str(p),winsound.SND_FILENAME|winsound.SND_ASYNC)
  self.run(task)
 def detect_device(self):
  self.status.configure(text=self.t('Поиск контроллера…','Searching for controller…'))
  def task():
   try:backend.prepare_connected_recovery()
   except Exception:
    self.q.put(('recovery',('missing',None)));raise
   self.q.put(('recovery',('ready',None)))
   self.setup_progress(100,self.t('Контроллер найден. Заводской файл сохранён.','Controller found. Factory firmware file preserved.'))
  self.run(task)
 def start_install(self,restore):
  if not restore and self.raw_samples is None:return
  title=self.t('Возврат штатных мелодий','Restore original melodies') if restore else self.t('Установка мелодии ','Install melody: ')+(self.target.get().lower() if self.lang=='ru' else ('power-off' if self.target.get()=='Выключения' else 'power-on'))
  text=(self.t('Будет записана сохранённая штатная прошивка.','The original firmware and both original melodies will be restored.') if restore else self.t('Будет заменена мелодия ','Replace melody: ')+(self.target.get().lower() if self.lang=='ru' else ('power-off' if self.target.get()=='Выключения' else 'power-on'))+self.t('. Вторая мелодия сохранится. Громкость обеих будет выровнена.','. The other melody is preserved. Both custom clips are loudness-balanced.'))+self.t('\n\nНе отключайте USB и не закрывайте программу до завершения записи.\n\nПродолжить?','\n\nKeep USB connected and the app open until installation finishes.\n\nContinue?')
  if not restore:
   text=self.t('Громкость обеих мелодий: ','Volume for both melodies: ')+self.t(*self.volume_names[self.volume.get()])+'\n\n'+text
  if not messagebox.askyesno(title,text,parent=self.root):return
  winsound.PlaySound(None,0);self.bar['value']=0
  volume=self.volume.get();image=self.image;samples=self.raw_samples;target='shutdown' if self.target.get()=='Выключения' else 'startup'
  def task():
   backend.install(image,restore,self.progress,samples=samples,target=target,volume=volume);self.q.put(('done',restore))
  self.installing=True
  self.run(task)
 def pump(self):
  try:
   while True:
    kind,data=self.q.get_nowait()
    if kind=='progress':
     self.bar['value']=data[0]
     self.status.configure(text=data[1] if self.lang=='ru' else ('✓' if data[0]>=100 else f'USB · {int(data[0])}%'))
    elif kind=='setup_progress':
     self.bar['value']=data[0];self.status.configure(text=data[1])
    elif kind=='recovery':
     self.recovery_state=data[0];self.update_recovery_status()
     if data[1] and not self.busy:self.status.configure(text=data[1])
    elif kind=='idle':self.installing=False;self.setbusy(False)
    elif kind in ('error','preflight_error'):
     self.status.configure(text=self.t('Операция остановлена.','Operation stopped.'))
     note=self.t('\n\nЕсли запись уже началась, оставьте USB подключённым и воспользуйтесь кнопкой возврата штатной мелодии.','\n\nIf writing already started, keep USB connected and use ↶ to restore the original firmware.') if self.installing and kind!='preflight_error' else ''
     messagebox.showerror(self.t('Не удалось завершить','Could not finish'),data+note,parent=self.root)
    elif kind=='loaded':
     self.path,self.total=data
     self.changing=True;self.startvar.set(0);self.lengthvar.set(min(3,self.total));self.changing=False
     self.startscale.configure(to=max(0,self.total-.01));self.startentry.configure(to=max(0,self.total-.01))
     self.pick.configure(text='♫\n'+pathlib.Path(self.path).name)
     self.detail.configure(text=f'{self.total:.2f} s   ·   ✂ ≤ 3.00 s')
     self.trim_changed();self.root.after(1,self.apply_trim)
    elif kind=='file':
     self.path,self.samples,self.image,self.raw_samples=data
     self.pick.configure(text='♫\n'+pathlib.Path(self.path).name)
     self.detail.configure(text=f'✓  {len(self.samples)/8000:.2f} / 3.00 s   ·   ≋')
     self.status.configure(text=self.t('Мелодия подготовлена. Подключите контроллер по USB.','✓  USB · Steam ×'))
    elif kind=='done':messagebox.showinfo(self.t('Готово','Done'),self.t('Штатная мелодия восстановлена.','Original melodies restored.') if data else self.t('Мелодия установлена. Выключите и включите контроллер.','Melody installed. Turn the controller off and on.'),parent=self.root)
  except queue.Empty:pass
  self.root.after(80,self.pump)
 def close(self):
  if self.busy:messagebox.showinfo(self.t('Операция выполняется','Busy'),self.t('Дождитесь завершения текущей операции.','Wait for the current operation to finish.'),parent=self.root);return
  self.closed=True;winsound.PlaySound(None,0);self.root.destroy()

if __name__=='__main__':
 root=tk.Tk();app=App(root,auto_prepare='--smoke-ui' not in sys.argv)
 if '--smoke-ui' in sys.argv:
  root.update();assert len(app.controls)==18;root.destroy()
 else:root.mainloop()
