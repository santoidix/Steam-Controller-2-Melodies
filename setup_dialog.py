"""Graphical setup for external dependencies; no downloads or firmware writes."""
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import webbrowser
import backend
import preferences


def show(parent,translate,need_audio=True):
    t=translate
    dialog=tk.Toplevel(parent)
    dialog.title(t('Настройка SC2Melodies','SC2Melodies setup'))
    dialog.configure(bg='#171d25')
    dialog.transient(parent)
    dialog.geometry('620x440')
    dialog.minsize(560,420)
    dialog.grab_set()
    result={'ok':False}
    values=preferences.load()
    body=ttk.Frame(dialog,padding=22);body.pack(fill='both',expand=True)
    ttk.Label(body,text=t('Файлы на вашем компьютере','Files on your computer'),font=('Segoe UI',15,'bold')).pack(anchor='w')
    ttk.Label(body,text=t('Прошивку ищем в Steam. FFmpeg нужен для обработки звука.','Firmware is located in Steam. FFmpeg is needed to process audio.'),wraplength=540).pack(anchor='w',pady=(8,16))
    entries={}
    for key,title in [('stock','IBEX_FW_6ACFF323.fw'),('ffmpeg','ffmpeg.exe')]:
        ttk.Label(body,text=title).pack(anchor='w')
        row=ttk.Frame(body);row.pack(fill='x',pady=(4,12))
        variable=tk.StringVar(value=values.get(key,''));entries[key]=variable
        ttk.Entry(row,textvariable=variable).pack(side='left',fill='x',expand=True)
        def browse(k=key,v=variable):
            filetypes=[('Firmware','*.fw')] if k=='stock' else [('FFmpeg','ffmpeg.exe')]
            path=filedialog.askopenfilename(parent=dialog,title=t('Выберите файл','Choose file'),filetypes=filetypes)
            if path:v.set(path)
        ttk.Button(row,text='…',width=3,command=browse).pack(side='right',padx=(8,0))
    ttk.Button(body,text=t('Где взять FFmpeg ↗','Get FFmpeg ↗'),style='Lang.TButton',command=lambda:webbrowser.open('https://ffmpeg.org/download.html#build-windows')).pack(anchor='w')
    ttk.Label(body,text=t('Скачайте сборку Windows, распакуйте архив и выберите bin/ffmpeg.exe. Если Steam не содержит указанную прошивку, эта версия программы не подходит.','Download and extract a Windows build, then choose bin/ffmpeg.exe. If Steam does not contain the exact firmware, this app version cannot be used.'),wraplength=540,style='Sub.TLabel').pack(anchor='w',pady=12)
    buttons=ttk.Frame(body);buttons.pack(side='bottom',fill='x')
    def save():
        try:
            backend.configure_dependencies(entries['stock'].get().strip(),entries['ffmpeg'].get().strip())
            backend.stock()
            if need_audio:backend.ffmpeg()
        except Exception as exc:
            messagebox.showerror(t('Проверьте файлы','Check the files'),str(exc),parent=dialog)
            return
        result['ok']=True;dialog.destroy()
    ttk.Button(buttons,text=t('Сохранить','Save'),style='Lang.TButton',command=save).pack(side='right')
    ttk.Button(buttons,text=t('Отмена','Cancel'),style='Lang.TButton',command=dialog.destroy).pack(side='right',padx=8)
    parent.wait_window(dialog)
    return result['ok']
