import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
from appearance import dark_titlebar
from browser_session import BROWSERS


class BrowserSessionDialog(ctk.CTkToplevel):
    def __init__(self,app):
        super().__init__(app);self.app=app
        self.title('Tuo istunto selaimesta');self.geometry('620x390');self.resizable(False,False)
        self.configure(fg_color='#101010');self.transient(app)
        try:self.iconbitmap(app.iconbitmap())
        except tk.TclError:pass
        self.after(100,lambda:dark_titlebar(self))
        self.browser=tk.StringVar(value=app.session_browser if app.session_browser in BROWSERS else 'Opera')
        self.profile=tk.StringVar()
        ctk.CTkLabel(self,text='Tuo YouTube-istunto',font=('Segoe UI',23,'bold')).pack(anchor='w',padx=22,pady=(18,8))
        ctk.CTkLabel(self,text='Kirjaudu ensin YouTubeen valitussa selaimessa. Tuonti tallentaa vain\nYouTube-evästeet, salattuina tälle Windows-käyttäjälle.',justify='left',text_color='#bbbbbb').pack(anchor='w',padx=22)
        ctk.CTkOptionMenu(self,variable=self.browser,values=list(BROWSERS),width=210,fg_color='#282828',button_color='#333333').pack(anchor='w',padx=22,pady=14)
        ctk.CTkLabel(self,text='Profiilikansio (valinnainen; tyhjä = selaimen oletus)',text_color='#bbbbbb').pack(anchor='w',padx=22)
        row=ctk.CTkFrame(self,fg_color='transparent');row.pack(fill='x',padx=22,pady=(3,8))
        ctk.CTkEntry(row,textvariable=self.profile,width=460,height=34).pack(side='left')
        ctk.CTkButton(row,text='Valitse…',width=100,command=self.choose_profile,fg_color='#333333').pack(side='right')
        ctk.CTkLabel(self,text='Jos selain lukitsee tiedot, sulje se itse ja yritä uudelleen.\nJos selaimen salaus estää tuonnin, käytä YouTube-evästeet-tiedostotuontia.',justify='left',text_color='#aaaaaa').pack(anchor='w',padx=22,pady=8)
        actions=ctk.CTkFrame(self,fg_color='transparent');actions.pack(fill='x',padx=22,pady=12)
        spotify=app.source.get()=='Spotify (spotDL)'
        ctk.CTkButton(actions,text='Tuo istunto',command=self.start,width=155,corner_radius=12,fg_color='#1ed760' if spotify else '#e83b46',text_color='#08150d' if spotify else '#ffffff').pack(side='left')
        ctk.CTkButton(actions,text='Peruuta',command=self.destroy,width=100,corner_radius=12,fg_color='#333333').pack(side='right')
    def choose_profile(self):
        path=filedialog.askdirectory(parent=self,title='Valitse selaimen profiilikansio')
        if path:self.profile.set(path)
    def start(self):
        if self.app.busy:return
        self.app.import_browser_session(self.browser.get(),self.profile.get().strip());self.destroy()
