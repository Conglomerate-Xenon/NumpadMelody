"""Numpad Melody - ranked battle — тренажёр цифровой клавиатуры для Linux."""
from linux_io import Lock, Sound, translate
import webbrowser
TITLE="Numpad Melody - ranked battle"
CHANNEL="https://x.com/xenon_corp5"

import json
import os
from pathlib import Path
import random
import scores
from tkinter import ttk
import time
import tkinter as tk
from tkinter import font, messagebox

BG, TILE, TEXT = "#10111C", "#22243B", "#ECEEFF"
COLORS = ("#65EAC1", "#FFB765", "#95BCFF", "#D5A1FF", "#FF94B8", "#FFE16B", "#65DDF7")
LEVELS = {2:"Double Tap", 3:"Triple Tap", 5:"Rapid Fire", 10:"Lightning",
          15:"Perfect Rhythm", 25:"Unstoppable", 50:"Key Master", 100:"NumPad Legend"}
MODES = {"Practice":0.0, "Easy":2.0, "Medium":1.0, "Hard":0.5}
SAVED_MODES = dict(zip(("Тренировка", "Легко", "Средне", "Сложно"), MODES))
CONFIG = scores.HOME / "settings.json"
num_lock = Lock()


def config():
    try:
        data = json.loads(CONFIG.read_text(encoding="utf8"))
        if isinstance(data, dict) and type(data.get("size")) is int:
            return data
    except (OSError, ValueError):
        pass
    return {}


def work_area():
    return 0,26,window.winfo_screenwidth(),window.winfo_screenheight()-44


def pick(items, previous):
    return random.choice([x for x in items if x != previous])


import math

import array
# Мелодия в ля миноре. Каждое нажатие двигает её на одну ноту.
TUNE = (69,72,76,79, 81,79,76,72, 65,69,72,76, 79,76,72,69,
        67,72,76,79, 84,83,79,76, 67,71,74,79, 76,74,71,67)


RATE = 22050


def synth(note):
    freq = 440 * 2**((note-69)/12)
    out = array.array("h")
    for i in range(int(.85*RATE)):
        t = i/RATE
        p = math.tau*freq*t
        env = min(1,t/.005)*math.exp(-5*t)*min(1,(.85-t)/.06)
        tone = (math.sin(p)+.36*math.sin(1.003*p)+.34*math.sin(.5*p)
                +.42*math.exp(-11*t)*math.sin(2.003*p)
                +.18*math.exp(-18*t)*math.sin(3.99*p))
        out.append(int(5100*env*tone))
    return out


class Music(Sound):
    def __init__(self):
        super().__init__(RATE,TUNE,synth)


class Banner:
    """Окно без рамки. Выбираем свободное место рядом с полем."""
    def __init__(self, root):
        self.root = root
        self.win = w = tk.Toplevel(root)
        w.withdraw()
        w.overrideredirect(True)
        w.configure(bg="#15152B", takefocus=False)
        w.attributes("-topmost", True)
        self.canvas = tk.Canvas(w, bg="#15152B", highlightthickness=0, takefocus=False)
        self.canvas.pack(fill="both", expand=True)
        self.timer = None

    def hide(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.win.withdraw()

    def show(self, count, word):
        self.hide()
        l,t,r,b = work_area()
        root = self.root
        x,y = root.winfo_rootx(),root.winfo_rooty()
        right,bottom = x+root.winfo_width(),y+root.winfo_height()
        above,below = root.winfo_y()-t-8, b-bottom-16
        left,rs = x-l-16, r-right-16
        if max(above,below) >= 80 or max(left,rs)<170:
            width = min(580,r-l)
            height = min(130,max(54,above,below))
            px = min(r-width,max(l,(x+right-width)//2))
            py = t+above-height if above>=below else bottom+16
        else:
            width = min(460,max(left,rs))
            height = 130
            px = x-16-width if left>=rs else right+16
            py = (y+bottom-height)//2
        py = max(t,min(b-height,py))
        self.win.geometry(f"{width}x{height}+{px}+{py}")
        c = self.canvas
        c.delete("all")
        color = COLORS[list(LEVELS).index(min(count,100)) % len(COLORS)]
        self.font = font.Font(family="DejaVu Sans", weight="bold", slant="italic", size=-int(height*.47))
        for size in range(int(height*.47),11,-2):
            self.font.configure(size=-size)
            if self.font.measure(word.upper())<=width-26:
                break
        for label,cy,face,ink in [
            (word.upper(),height*.38,self.font,color),
            (f"×{count}   IN A ROW",height*.78,("DejaVu Sans",-int(height*.21),"bold"),"white")]:
            for dx,dy in ((-2,0),(2,0),(0,-2),(0,2),(2,4),(-2,3),(0,0)):
                c.create_text(width//2+dx,cy+dy,text=label,font=face,
                              fill=ink if (dx,dy)==(0,0) else BG)
        self.win.attributes("-alpha",1.0)
        self.win.deiconify()
        self.win.lift()
        self.fade(12)

    def fade(self, step):
        self.timer = None
        if step == 0:
            self.hide()
            return
        self.win.attributes("-alpha",step/12)
        self.timer = self.root.after(850 if step==12 else 30,self.fade,step-1)


def ask_play_again(parent, reason, mode, streak):
    """Keep button captions in English regardless of the system locale."""
    win = tk.Toplevel(parent)
    win.withdraw()
    win.title(TITLE)
    win.transient(parent)
    win.resizable(False, False)
    win.configure(bg=BG)
    result = False

    def choose(value):
        nonlocal result
        result = value
        win.destroy()

    tk.Label(win, text=f"{reason} · {mode}", bg=BG, fg=TEXT,
             font=("DejaVu Sans", 12, "bold")).pack(padx=26, pady=(18, 3))
    tk.Label(win, text=f"Streak: {streak}", bg=BG, fg=COLORS[0],
             font=("DejaVu Sans", 11)).pack()
    tk.Label(win, text="Play again?", bg=BG, fg=TEXT,
             font=("DejaVu Sans", 13, "bold")).pack(pady=(15, 10))
    row = tk.Frame(win, bg=BG)
    row.pack(padx=20, pady=(0, 18))
    buttons = []
    for label, value, bg, fg in (("Yes", True, COLORS[0], BG), ("No", False, TILE, TEXT)):
        button = tk.Button(row, text=label, command=lambda v=value: choose(v),
                           bg=bg, fg=fg, activebackground=COLORS[1], activeforeground=BG,
                           font=("DejaVu Sans", 11, "bold"), width=9, pady=5, relief="flat",
                           highlightbackground=BG, highlightcolor=TEXT, highlightthickness=2)
        button.pack(side="left", padx=4)
        button.bind("<Return>", lambda e: e.widget.invoke())
        buttons.append(button)
    win.protocol("WM_DELETE_WINDOW", lambda: choose(False))
    win.bind("<Escape>", lambda e: choose(False))
    win.update_idletasks()
    width, height = win.winfo_reqwidth(), win.winfo_reqheight()
    x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
    win.geometry(f"+{max(0, x)}+{max(0, y)}")
    win.deiconify()
    if not win.winfo_viewable():
        win.wait_visibility()
    win.grab_set()
    buttons[0].focus_set()
    parent.wait_window(win)
    return result


class Game:
    def __init__(self, root):
        self.root = root
        self.splash=None
        self.options=self.board=None
        self.refresh_board=None
        self.board_level=None
        self.reload_job=None
        self.icon=tk.PhotoImage(file=str(scores.BASE/"NumpadMelody.png"))
        root.iconphoto(True,self.icon)
        root.resizable(False,False)
        self.canvas = tk.Canvas(root,bg=BG,highlightthickness=0)
        self.canvas.pack()
        self.banner = Banner(root)
        self.music = Music()
        self.db = scores.Scores()
        self.pending = None
        self.paused = False
        self.started = time.monotonic()
        data = config()
        self.mode = data.get("mode","Practice")
        self.mode = SAVED_MODES.get(self.mode, self.mode)
        if self.mode not in tuple(MODES):
            self.mode = "Practice"
        self.deadline = None
        self.melody = data.get("melody",True)
        self.ask = data.get("ask",True)
        self.effects = data.get("effects",True)
        self.external = data.get("external",False)
        self.caption_job=None
        self.dialog = self.timer = self.wrong = None
        self.held = set()
        self.physical={}
        self.key_since={}
        self.released=None
        self.sixes = 0
        self.hits = self.errors = self.streak = 0
        self.target = self.color = None
        self.enabled = num_lock()
        self.advance()
        self.play_button=tk.Button(root,text="Play Again  ·  Space",command=self.play_again,
            font=("DejaVu Sans",-17,"bold"),bg=COLORS[0],activebackground="#ACFFE6",
            fg=BG,activeforeground=BG,relief="flat",cursor="hand2",takefocus=False)
        l,t,r,b=work_area()
        self.resize(data.get("size",min(540,max(300,r-l-920))))
        self.intro()
        root.bind("<KeyPress>",self.press)
        root.bind("<KeyRelease>",self.key_up)
        root.bind("<FocusOut>",self.blur)
        root.bind("<Escape>",lambda e:self.close())
        root.protocol("WM_DELETE_WINDOW",self.close)
        self.settings(startup=True)
        self.ranking(startup=True)
        self.arrange()
        self.options.deiconify()
        self.board.deiconify()
        self.root.after_idle(self.activate_game)
        self.poll()
        self.tick()

    def activate_game(self):
        if not self.dialog:
            self.root.deiconify()
            self.root.lift()
            self.root.focus_set()

    def play_again(self):
        if self.paused and not self.dialog:
            self.restart()
            self.activate_game()

    def playing(self):
        # У дочерних окон общий дисплей. Проверяем, где именно находится фокус.
        focus=str(self.root.tk.call("focus","-displayof",self.root._w))
        return focus in (self.root._w,str(self.canvas),str(self.play_button))

    def arrange(self):
        self.root.update_idletasks()
        l,t,r,b=work_area()
        left=self.options.winfo_reqwidth()+18 if self.options else 0
        right=self.board.winfo_reqwidth()+18 if self.board else 0
        available=r-l-left-right-self.side-16
        x=l+left+available//2 if available>=0 else l+(r-l-self.side)//2
        y=t+max(0,(b-t-self.side-40)//2)
        self.root.geometry(f"{self.side}x{self.side}+{x}+{y}")
        for w,is_left in ((self.options,True),(self.board,False)):
            if w is None:
                continue
            width=w.winfo_reqwidth()
            height=w.winfo_reqheight()
            px=l+3 if is_left else max(l,r-width-19)
            py=t+max(0,(b-t-height-44)//2)
            w.geometry(f"+{px}+{py}")

    def show_panel(self,w):
        w.deiconify()
        w.lift()
        w.focus_set()

    def bind_panel(self,w):
        w.bind("<F2>",lambda e:self.ranking())
        w.bind("<F3>",lambda e:self.settings())

    def schedule_refresh(self):
        if self.refresh_board and self.reload_job is None:
            self.reload_job=self.root.after(350,self.update_board)

    def update_board(self):
        self.reload_job=None
        if self.refresh_board:
            self.refresh_board()


    def intro(self):
        self.root.title(TITLE)
        self.splash = tk.Canvas(self.root,bg=BG,highlightthickness=0,cursor="hand2")
        self.splash.place(x=0,y=0,relwidth=1,relheight=1)
        self.splash.bind("<Button-1>",lambda e:self.skip())
        self.epoch=time.monotonic()
        self.intro_job=None
        self.frame()

    def frame(self):
        self.intro_job=None
        t=time.monotonic()-self.epoch
        if t>=2.6:
            self.skip()
            return
        c=self.splash
        s=self.side
        c.delete("all")
        def mix(a,b,k):
            k=max(0,min(1,k))
            return "#"+"".join(f"{round(int(a[i:i+2],16)*(1-k)+int(b[i:i+2],16)*k):02x}" for i in (1,3,5))
        def title(y,text,size,color,start):
            f=min(1,max(0,(t-start)*3.3))
            c.create_text(s*.5,s*(y+.032*(1-f)**3),text=text,
                          fill=mix(BG,color,f),font=("DejaVu Sans",-max(10,int(s*size)),"bold"))
        for j in range(9):
            row,col=divmod(j,3)
            u=max(0,t-.065*(row*3+col))
            k=1-(1-min(1,u*3.5))**3
            glow=math.exp(-((t-.58-.15*((0,1,2,5,8,7,6,3,4).index(j)))/.20)**2)
            x=s*(.5+(col-1)*.112)
            y=s*(.302+(row-1)*.112+.04*(1-k))
            r=s*(.046+.005*glow)*k
            a=r*.55
            color=COLORS[j%len(COLORS)]
            if j==4:
                color=COLORS[0]
                glow=max(glow,min(1,max(0,(t-1.6)*4)))
            c.create_polygon(x-a,y-r,x+a,y-r,x+r,y-r,x+r,y-a,x+r,y+a,x+r,y+r,
                             x+a,y+r,x-a,y+r,x-r,y+r,x-r,y+a,x-r,y-a,x-r,y-r,
                             smooth=True,fill=mix(BG,mix("#30314E",color,glow),k))
            c.create_text(x,y,text=str((7,8,9,4,5,6,1,2,3)[j]),
                          font=("DejaVu Sans",-max(1,int(s*.052*k)),"bold"),fill=mix(BG,mix(TEXT,BG,glow),k))
        title(.566,"Numpad Melody",.088,TEXT,.28)
        title(.657,"- ranked battle",.049,COLORS[0],.54)
        for i in range(29):
            x=s*(.15+.025*i)
            h=s*(.005+.043*math.sin(math.pi*i/28)**2*(.5+.5*math.sin(t*9-i*.65)))
            c.create_line(x,s*.79-h,x,s*.79+h,width=max(2,s*.009),capstyle="round",
                          fill=mix("#AB88FF",COLORS[0],i/28))
        title(.917,"Press Space or click to skip",.029,"#B2B4D3",.65)
        self.intro_job=self.root.after(20,self.frame)

    def skip(self):
        if self.splash is None:
            return
        if self.intro_job is not None:
            self.root.after_cancel(self.intro_job)
        self.splash.destroy()
        self.splash=None
        self.started=time.monotonic()
        self.deadline=None
        self.draw()
        # Не прерываем ввод ника, если пользователь уже перешёл в рейтинг.

    def help_window(self):
        if self.dialog or self.pending or self.splash is not None:
            return
        self.sixes=0
        self.deadline=None
        self.banner.hide()
        w=self.dialog=tk.Toplevel(self.root)
        w.title(TITLE+" · Help")
        w.configure(bg=BG)
        w.transient(self.root)
        l,t,r,b=work_area()
        width,height=min(510,r-l-40),min(615,b-t-65)
        w.geometry(f"{width}x{height}+{l+(r-l-width)//2}+{t+(b-t-height)//2}")
        def close(event=None):
            self.held.clear()
            self.dialog=None
            w.destroy()
            self.root.focus_set()
        def visit(event=None):
            try:
                if webbrowser.open(CHANNEL):
                    return
            except Exception:
                pass
            messagebox.showinfo("X · @xenon_corp5",CHANNEL,parent=w)
        w.protocol("WM_DELETE_WINDOW",close)
        w.bind("<Escape>",close)
        tk.Label(w,text=TITLE,bg=BG,fg=TEXT,font=("DejaVu Sans",14,"bold")).pack(pady=(15,6))
        tk.Button(w,text="Close",command=close,bg=TILE,fg=TEXT,relief="flat",
                  font=("DejaVu Sans",10),pady=5).pack(side="bottom",fill="x",padx=20,pady=(0,12))
        tk.Button(w,text="Follow @xenon_corp5 on X  ↗",command=visit,cursor="hand2",bg=COLORS[0],
                  fg=BG,font=("DejaVu Sans",-15,"bold"),relief="flat",pady=7).pack(side="bottom",fill="x",padx=20,pady=8)
        body=tk.Frame(w,bg=BG)
        body.pack(fill="both",expand=True,padx=15)
        scroll=ttk.Scrollbar(body)
        scroll.pack(side="right",fill="y")
        text=tk.Text(body,bg=BG,fg=TEXT,wrap="word",relief="flat",font=("DejaVu Sans",-15),
                     padx=7,spacing3=4,yscrollcommand=scroll.set)
        text.pack(fill="both",expand=True)
        scroll.configure(command=text.yview)
        text.tag_configure("h",font=("DejaVu Sans",-15,"bold"),foreground=COLORS[0],spacing1=7)
        for heading,desc in [
            ("How to play","Turn on Num Lock and press the highlighted number on your numeric keypad. Each correct key plays the next note. The number row above the letters does not count."),
            ("Three windows at startup","Settings opens on the left and the leaderboard on the right. Minimize either window with the minus button. Press F2 or F3 to bring it back. The timer pauses while you use another window. Click the game board to resume."),
            ("Playing in a virtual machine","If a number stays lit and key presses stop registering, click the board. This restores focus and clears stuck keys without losing your streak."),
            ("Practice","Play without a timer. A mistake resets your streak, but you can keep playing. Practice scores do not count toward the leaderboard."),
            ("Timed modes","You have 2 seconds per key on Easy, 1 second on Medium and 0.5 seconds on Hard. A wrong key or a timeout ends the run. If you choose No, click Play Again or press Space on the board to restart."),
            ("F3 or three quick taps on 6 · Settings","Choose a difficulty and window size. You can turn off music, streak messages and the restart prompt. Click Save to apply changes. Settings stays open. Changing difficulty resets your run. In a virtual machine, keep streaks on the board instead of using a separate window."),
            ("F2 · Leaderboard","Save your name and country code. Your name, flag and scores are public when online. Compare best streaks by difficulty for this week, month, year or all time. Periods follow UTC."),
            ("F1 · Help    /    Esc · Close","Press Esc in the main window to quit. Click the X button below to open @xenon_corp5 in your browser.")]:
            text.insert("end",heading+"\n","h")
            text.insert("end",desc+"\n")
        text.configure(state="disabled")
        # X11 can map a Toplevel asynchronously; acquire the modal grab only
        # after its content is ready and the window is viewable.
        if not w.winfo_viewable():
            w.wait_visibility()
        w.grab_set()
        w.focus_set()

    def refocus(self,event):
        if event.y>self.offset:
            self.held.clear()
            self.physical.clear()
            self.key_since.clear()
            self.released=None
            self.canvas.focus_set()

    def resize(self,side):
        l,t,r,b = work_area()
        self.limit = min(r-l-40,b-t-95)
        self.side = side = min(self.limit,max(270,side))
        self.root.geometry(f"{side}x{side}+{l+(r-l-side)//2}+{t+(b-t-side-40)//2}")
        canvas = self.canvas
        canvas.configure(width=side,height=side)
        canvas.bind("<Button-1>",self.refocus)
        canvas.delete("all")
        self.tiles = {}
        top=34 if side<400 else 42
        field=side-top
        gap = field // 40
        canvas.create_rectangle(0,0,side,top,fill="#1B1B30",width=0)
        for x,label,fn in [(12,"Ranks  F2",self.ranking),(side*.415,"Settings  F3",self.settings)]:
            item=canvas.create_text(x,top/2,anchor="w",text=label,fill=TEXT,
                font=("DejaVu Sans",-min(16,max(11,int(side*.037))),"bold"))
            canvas.tag_bind(item,"<Button-1>",lambda e,action=fn:action())
        x,y=side-top/2-5,top/2
        radius=top*.345
        canvas.create_oval(x-radius,y-radius,x+radius,y+radius,fill=TILE,outline=COLORS[0],width=2,tags="info")
        canvas.create_text(x,y,text="?",font=("DejaVu Sans",-int(top*.5),"bold"),fill=COLORS[0],tags="info")
        canvas.tag_bind("info","<Button-1>",lambda e:self.help_window())
        canvas.tag_bind("info","<Enter>",lambda e:canvas.config(cursor="hand2"))
        canvas.tag_bind("info","<Leave>",lambda e:canvas.config(cursor=""))
        self.offset=top
        self.field=field
        size = (field - 4 * gap) // 3
        margin = (side - 3 * size - 2 * gap) // 2
        for index, digit in enumerate((7, 8, 9, 4, 5, 6, 1, 2, 3)):
            row, col = divmod(index, 3)
            x, y = margin + col * (size + gap), margin + top//2 + row * (size + gap)
            a, b, r = x + size, y + size, size // 7
            tile = canvas.create_polygon(
                x+r,y, a-r,y, a,y, a,y+r, a,b-r, a,b, a-r,b,
                x+r,b, x,b, x,b-r, x,y+r, x,y, smooth=True, width=3)
            label = canvas.create_text(x+size/2, y+size/2, text=str(digit),
                                       font=("DejaVu Sans", -int(size*.52), "bold"))
            self.tiles[digit] = tile, label
        self.track = canvas.create_rectangle(0,0,0,0,fill=TILE,width=0)
        self.bar = canvas.create_rectangle(0,0,0,0,width=0)
        self.clock = canvas.create_text(0,0,fill=BG,font=("DejaVu Sans", -max(11,size//9),"bold"))
        self.draw()

    def render_time(self,remaining):
        limit = MODES[self.mode]
        c = self.canvas
        if not limit or self.paused or not self.enabled:
            for obj in (self.track,self.bar,self.clock):
                c.itemconfigure(obj,state="hidden")
            return
        fraction = min(1,max(0,remaining/limit))
        gap = self.field//40
        h = max(3,gap//2)
        top = self.offset+(gap-h)//2
        end = self.side-gap
        c.coords(self.track,gap,top,end,top+h)
        c.coords(self.bar,gap,top,gap+(end-gap)*fraction,top+h)
        c.itemconfigure(self.track,state="normal")
        c.itemconfigure(self.bar,state="normal",fill=(
            "#FF526D" if fraction<=.25 else "#FFC260" if fraction<=.5 else "#65EAC1"))
        x,y = c.coords(self.tiles[self.target][1])
        c.coords(self.clock,x,y+self.field*.105)
        c.itemconfigure(self.clock,state="normal",text=f"{remaining:.2f} s")

    def expire(self,now):
        if self.deadline is None or now < self.deadline:
            return False
        self.lose("Time's up!")
        return True

    def clear_caption(self):
        if self.caption_job is not None:
            self.root.after_cancel(self.caption_job)
            self.caption_job=None
        self.canvas.delete("combo")

    def celebration(self,word):
        if self.external:
            self.banner.show(self.streak,word)
            return
        self.clear_caption()
        c=self.canvas
        color=COLORS[list(LEVELS).index(min(self.streak,100))%len(COLORS)]
        c.create_rectangle(0,0,self.side-self.offset-4,self.offset-1,
                           fill="#1B1B30",width=0,tags="combo")
        c.create_text((self.side-self.offset-4)//2,self.offset//2,
                      text=f"{word.upper()}  ×{self.streak}",fill=color,
                      font=("DejaVu Sans",-min(19,self.side//22),"bold"),tags="combo")
        self.caption_job=self.root.after(720,self.clear_caption)

    def restart(self):
        self.clear_caption()
        self.hits=self.streak=self.errors=self.sixes=0
        self.music.index=0
        self.started=time.monotonic()
        self.paused=False
        self.advance()
        self.reset_error()

    def lose(self,reason):
        self.deadline=None
        self.banner.hide()
        self.clear_caption()
        self.sixes=0
        self.paused=True
        elapsed=max(1,int((time.monotonic()-self.started)*1000))
        try:
            self.db.record(self.mode,self.streak,elapsed)
            if self.streak:
                self.schedule_refresh()
        except (scores.sqlite3.Error,OSError):
            messagebox.showwarning(TITLE,"Could not save your score.",parent=self.root)
        retry=True
        if self.ask:
            self.dialog=True
            try:
                retry=ask_play_again(self.root, reason, self.mode, self.streak)
            finally:
                self.dialog=None
            self.held.clear()
            self.root.focus_set()
        if retry:
            self.restart()
        else:
            self.draw()

    def tick(self):
        limit = MODES[self.mode]
        if self.splash is not None or not limit or self.paused or self.pending or self.dialog or not self.enabled or not self.playing():
            self.deadline = None
            self.root.after(60,self.tick)
            return
        now = time.monotonic()
        if self.deadline is None:
            self.deadline = now + limit
        self.expire(now)
        if self.deadline is not None:
            self.render_time(self.deadline-now)
        self.root.after(16,self.tick)

    def blur(self,event):
        self.physical.clear()
        self.key_since.clear()
        self.released=None
        self.held.clear()
        if not self.playing():
            self.deadline = None
            if not self.pending:
                self.sixes = 0
            self.banner.hide()

    def unstuck(self):
        if not self.physical:
            return
        now=time.monotonic()
        old=[code for code in self.physical if 0<=code<256 and
             now-self.key_since.get(code,now)>.08]
        if not old:
            return
        bits=num_lock.down()
        if not isinstance(bits,bytes) or len(bits)!=32:
            return
        for code in old:
            if not bits[code//8] & (1<<(code%8)):
                self.held.discard(self.physical.pop(code))
                self.key_since.pop(code,None)

    def poll(self):
        self.unstuck()
        enabled = num_lock()
        if enabled != self.enabled:
            self.deadline = None
            self.enabled = enabled
            self.held.clear()
            if not self.pending:
                self.sixes = 0
            self.draw()
        self.db.poll()
        self.root.after(120,self.poll)

    def advance(self):
        self.deadline = None
        self.target = pick(range(1,10),self.target)
        self.color = pick(COLORS,self.color)

    def draw(self):
        if self.splash is not None:
            return
        status = f"✓ {self.hits}    ×{self.streak}    Mistakes {self.errors}" if self.enabled else "Turn on Num Lock"
        if self.paused:
            status="Space to play again"
            self.play_button.configure(font=("DejaVu Sans",-min(19,self.side//17),"bold"))
            self.play_button.place(relx=.5,rely=.54,anchor="center",width=min(330,self.side-24),height=56)
            self.play_button.lift()
        else:
            self.play_button.place_forget()
        self.root.title(status+"   •   "+self.mode+"   |   "+TITLE)
        self.render_time(MODES[self.mode] if self.deadline is None else max(0,self.deadline-time.monotonic()))
        for digit,(tile,label) in self.tiles.items():
            active = not self.paused and self.enabled and digit == self.target
            self.canvas.itemconfigure(tile,fill=self.color if active else TILE,
                                      outline="#FF526D" if digit==self.wrong else "")
            self.canvas.itemconfigure(label,fill=BG if active else TEXT)

    def reset_error(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        self.timer = self.wrong = None
        self.draw()

    def key_up(self,event):
        physical=getattr(event,"keycode",None)
        self.key_since.pop(physical,None)
        key=self.physical.pop(physical,None) if physical is not None else None
        if key is None:
            key=translate(event)
        if key is not None:
            self.held.discard(key)
            self.released=(key,physical,getattr(event,"time",None))
        else:
            self.released=None

    def press(self,event):
        num_lock.observe(event)
        key=translate(event)
        physical=getattr(event,"keycode",None)
        stamp=getattr(event,"time",None)
        last=self.released
        self.released=None
        if key is None or self.dialog or key in self.held:
            return
        self.held.add(key)
        if physical is not None:
            self.physical[physical]=key
            self.key_since[physical]=time.monotonic()
        # Синтетическая пара X11 при удержании имеет одну метку времени.
        # Реальное отпускание учитываем сразу, независимо от загрузки Tk.
        if stamp and last==(key,physical,stamp):
            return
        if self.splash is not None:
            if key in (32,13,112,113,114):
                self.skip()
            if key not in (112,113,114):
                return
        if key==112:
            self.help_window()
            return
        if self.pending and key!=0x66:
            self.commit_six()
            return
        if key==0x71:
            self.ranking()
            return
        if key==0x72:
            self.settings()
            return
        if self.paused and key==32:
            self.play_again()
            return
        if key!=0x66:
            self.sixes=0
        if not 0x60<=key<=0x69 or not num_lock():
            return
        self.enabled=True
        digit=key-0x60
        if not self.paused and not self.pending and self.expire(time.monotonic()):
            return
        if digit==6:
            now=time.monotonic()
            if self.pending:
                self.root.after_cancel(self.pending)
                self.pending=None
            elif not self.sixes or now-self.last>1:
                self.sixes=0
                self.saved=(self.hits,self.errors,self.streak,self.target,self.color,self.music.index)
            self.sixes+=1
            self.last=now
            if self.sixes==3:
                self.hits,self.errors,self.streak,self.target,self.color,self.music.index=self.saved
                self.sixes=0
                self.reset_error()
                self.settings()
                return
            if MODES[self.mode] and self.target!=6 and not self.paused:
                self.pending=self.root.after(450,self.commit_six)
                self.deadline=None
                return
        if self.paused:
            return
        if digit!=self.target and MODES[self.mode]:
            self.lose("Wrong key")
            return
        self.reset_error()
        if digit==self.target:
            if self.melody:
                self.music.play()
            self.hits += 1
            self.streak += 1
            self.advance()
            word = LEVELS.get(self.streak)
            if self.streak>100 and self.streak%25==0:
                word = LEVELS[100]
            if word:
                if self.effects:
                    self.celebration(word)
        else:
            self.streak = 0
            self.banner.hide()
            self.clear_caption()
            self.wrong = digit
            self.timer = self.root.after(220,self.reset_error)
            self.errors += 1
        self.draw()
        if MODES[self.mode] and self.deadline is None:
            self.deadline = time.monotonic()+MODES[self.mode]

    def commit_six(self):
        if self.pending:
            self.root.after_cancel(self.pending)
            self.pending=None
            self.lose("Wrong key")

    def ranking(self,startup=False):
        if self.dialog or self.pending:
            return
        self.sixes=0
        self.deadline = None
        self.banner.hide()
        if self.board is not None:
            self.show_panel(self.board)
            self.schedule_refresh()
            return
        w=self.board=tk.Toplevel(self.root)
        w.withdraw()
        w.title("Leaderboard  ·  Numpad Melody")
        w.configure(bg=BG)
        w.resizable(False,False)
        self.bind_panel(w)
        db=self.db
        head=tk.Frame(w,bg=BG)
        head.pack(fill="x",padx=10,pady=(15,5))
        tk.Label(head,text="Leaderboard",font=("DejaVu Sans",18,"bold"),bg=BG,fg=TEXT).pack(side="left")
        tk.Label(head,text="TOP 100   /   UTC",font=("DejaVu Sans",-13,"bold"),bg=BG,fg=COLORS[0]).pack(side="right")
        profile=tk.Frame(w,bg=BG)
        profile.pack(fill="x",padx=10,pady=6)
        nick=tk.Entry(profile,width=13,bg=TILE,fg=TEXT,insertbackground=TEXT,font=("DejaVu Sans",-15))
        nick.insert(0,db.nick)
        flag=ttk.Combobox(profile,values=scores.CODES,width=5,state="readonly")
        flag.set(db.country)
        info=tk.StringVar(value="")
        def save():
            try:
                db.save_profile(nick.get().strip(),flag.get())
                info.set("Profile saved for future games")
            except ValueError:
                info.set("Use 3–18 letters, digits, hyphens or underscores")
            except OSError:
                info.set("Could not save profile")
        for el in (tk.Label(profile,text="Name",bg=BG,fg=TEXT),nick,
                   tk.Label(profile,text="Flag",bg=BG,fg=TEXT),flag,
                   tk.Button(profile,text="Save",command=save,relief="flat",bg=COLORS[0],fg=BG)):
            el.pack(side="left",padx=(0,8))
        tk.Label(w,text="Your name, flag and scores are public when online."
                 if db.online else "Local scores only. Set up online.json to play online.",
                 fg="#B6BAD8",bg=BG,font=("DejaVu Sans",9),wraplength=390).pack(anchor="w",padx=10)
        controls=tk.Frame(w,bg=BG)
        controls.pack(fill="x",padx=10,pady=10)
        def combo(values,index,width):
            box=ttk.Combobox(controls,values=values,state="readonly",width=width)
            box.current(index)
            box.pack(side="left",padx=(0,9))
            box.bind("<<ComboboxSelected>>",lambda e:refresh())
            return box
        source=combo(("Global","Local"),0 if db.online else 1,11)
        level=combo(scores.MODES,scores.MODES.index(self.mode) if self.mode in scores.MODES else 0,9)
        self.board_level=level
        period=combo(scores.PERIODS,0,10)
        tk.Button(controls,text="Refresh",command=lambda:refresh(),relief="flat",bg=TILE,fg=TEXT).pack(side="right")
        style=ttk.Style(w)
        style.theme_use("clam")
        style.configure("NR.Treeview",rowheight=31,background=TILE,fieldbackground=TILE,foreground=TEXT,borderwidth=0)
        style.configure("NR.Treeview.Heading",background="#353654",foreground=TEXT,relief="flat")
        frame=tk.Frame(w,bg=BG)
        frame.pack(fill="both",expand=True,padx=10)
        tree=ttk.Treeview(frame,style="NR.Treeview",columns=("rank","name","score","date"),
                          height=max(4,min(12,(w.winfo_screenheight()-370)//31)))
        for key,title,width in [("#0","Flag",54),("rank","Rank",53),("name","Player",144),
                                ("score","Streak",58),("date","Date (UTC)",96)]:
            tree.column(key,width=width,anchor="w" if key in ("#0","name") else "center")
            tree.heading(key,text=title)
        scroll=ttk.Scrollbar(frame,command=tree.yview)
        scroll.pack(side="right",fill="y")
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(fill="both",expand=True)
        tree.tag_configure("top",foreground="#FFE16B")
        images={}
        version=0
        def refresh():
            nonlocal version
            version+=1
            ticket=version
            tree.delete(*tree.get_children())
            info.set("Loading…")
            def show(rows,error):
                if self.board is not w or version!=ticket:
                    return
                for i,row in enumerate(rows or [],1):
                    code=row["country"]
                    if code not in scores.CODES:
                        continue
                    if code not in images:
                        images[code]=tk.PhotoImage(file=str(scores.BASE/"flags"/(code+".png")))
                    tree.insert("","end",image=images[code],values=(i,row["nick"],row["score"],
                                row["achieved"][:10]),tags=("top",) if i<=3 else ())
                info.set(error or ("No scores yet" if not rows else
                         ("Best runs on this computer" if source.current() else "Best streak per player")))
            if source.current():
                show(db.local(level.current()+1,period.current()),"")
            elif db.online:
                db.jobs.put(("board",dict(p_mode=level.current()+1,p_span=scores.SPAN[period.current()]),show))
            else:
                info.set("Server not connected")
        tk.Label(w,textvariable=info,wraplength=390,fg=COLORS[0],bg=BG).pack(pady=(8,0))
        state=tk.Label(w,fg="#B6BAD8",bg=BG,wraplength=390)
        state.pack(pady=(0,10))
        def sync():
            state.configure(text=db.status)
            w.after(500,sync)
        def close():
            self.board=None
            self.board_level=None
            self.refresh_board=None
            self.held.clear()
            w.destroy()
            self.activate_game()
        w.protocol("WM_DELETE_WINDOW",close)
        w.bind("<Escape>",lambda e:close())
        self.refresh_board=refresh
        sync()
        refresh()
        if not startup:
            self.arrange()
            self.show_panel(w)

    def settings(self,startup=False):
        if self.dialog or self.pending:
            return
        self.sixes=0
        self.deadline = None
        self.banner.hide()

        if self.options is not None:
            self.show_panel(self.options)
            return
        w=self.options=tk.Toplevel(self.root)
        w.withdraw()
        w.title("Settings  ·  Numpad Melody")
        w.configure(bg=BG)
        w.resizable(False,False)
        self.bind_panel(w)
        size = tk.IntVar(value=self.side)
        ask = tk.BooleanVar(value=self.ask)
        effects = tk.BooleanVar(value=self.effects)
        external = tk.BooleanVar(value=self.external)
        style = dict(bg=BG,fg=TEXT,font=("DejaVu Sans",-15))
        tk.Label(w,text="Window size (pixels)",**style).pack(anchor="w",padx=24,pady=(20,0))
        tk.Scale(w,from_=270,to=self.limit,orient="horizontal",variable=size,length=320,
                 troughcolor=TILE,highlightthickness=0,activebackground=COLORS[0],**style).pack(padx=24)
        mode = tk.StringVar(value=self.mode)
        tk.Label(w,text="Time per key",**style).pack(anchor="w",padx=24,pady=(12,4))
        grid = tk.Frame(w,bg=BG)
        grid.pack(fill="x",padx=22,pady=(0,10))
        for index,(name,seconds) in enumerate(MODES.items()):
            caption = name if not seconds else f"{name} · {seconds:g} s"
            tk.Radiobutton(grid,text=caption,variable=mode,value=name,indicatoron=False,
                bg=TILE,fg=TEXT,selectcolor="#5750B6",activebackground="#46417E",
                activeforeground=TEXT,font=("DejaVu Sans",-13,"bold"),relief="flat",
                borderwidth=0,pady=8,highlightthickness=0).grid(
                row=index//2,column=index%2,sticky="ew",padx=3,pady=3)
        for col in (0,1):
            grid.columnconfigure(col,weight=1,uniform="speed")
        melody = tk.BooleanVar(value=self.melody)
        for label,var in [("Show streaks",effects),("Show streaks in a separate window",external),("Ask before restarting",ask),
                          ("Play a note for each correct key",melody)]:
            tk.Checkbutton(w,text=label,variable=var,selectcolor=TILE,activebackground=BG,
                           activeforeground=TEXT,**style).pack(anchor="w",padx=21,pady=5)

        if self.music.error:
            tk.Label(w,text="Some notes could not be loaded",fg="#FF927B",bg=BG).pack()

        def cancel():
            self.held.clear()
            self.options=None
            w.destroy()
            self.activate_game()

        def apply():
            self.melody = melody.get()
            self.ask,self.effects = ask.get(),effects.get()
            self.external=external.get()
            if self.mode!=mode.get():
                self.mode=mode.get()
                if self.board_level is not None and self.mode in scores.MODES:
                    self.board_level.current(scores.MODES.index(self.mode))
                    self.schedule_refresh()
                self.restart()
            if size.get()!=self.side:
                self.resize(size.get())
                self.arrange()
            try:
                CONFIG.parent.mkdir(parents=True,exist_ok=True)
                CONFIG.write_text(json.dumps(dict(size=self.side,melody=self.melody,mode=next(k for k,v in SAVED_MODES.items() if v==self.mode),ask=self.ask,effects=self.effects,external=self.external)),encoding="utf8")
            except OSError:
                messagebox.showwarning(TITLE,"Settings apply to this session only.",parent=w)
            self.activate_game()

        tk.Button(w,text="Save",command=apply,bg=COLORS[0],fg=BG,relief="flat",
                  font=("DejaVu Sans",-15,"bold"),pady=7).pack(fill="x",padx=24,pady=14)
        if not startup:
            self.arrange()
            self.show_panel(w)
        w.bind("<Escape>",lambda e:cancel())
        w.bind("<Return>",lambda e:apply())
        w.protocol("WM_DELETE_WINDOW",cancel)

    def close(self):
        if not hasattr(self,"closing"):
            self.closing=time.monotonic()
        if self.db.jobs.unfinished_tasks and time.monotonic()-self.closing<10:
            self.dialog=True
            self.root.title(TITLE+" · Finishing sync…")
            self.root.after(150,self.close)
            return
        num_lock.close()
        self.music.close()
        self.db.db.close()
        self.root.destroy()


if __name__=="__main__":
    os.umask(0o077)
    try:
        window = tk.Tk(className="NumpadMelody")
    except tk.TclError as exc:
        raise SystemExit(f"Requires an X11 or XWayland session. {exc}")
    game = Game(window)
    window.mainloop()
