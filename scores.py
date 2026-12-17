"""Локальные рекорды и клиент Supabase. Сетевые запросы выполняются по очереди."""
import datetime as dt
import json
import os
from pathlib import Path
import queue
import re
import sqlite3
import threading
import time
import ssl
import socket
import http.client
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = Path(__file__).resolve().parent
HOME = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "NumRush"
MODES = ("Легко", "Средне", "Сложно")
PERIODS = ("Всё время", "Год", "Месяц", "Неделя")
SPAN = ("all","year","month","week")
CODES = (BASE/"codes.txt").read_text().split()
NICK = r"[A-Za-zА-Яа-яЁё0-9_-]{3,18}"


def start(index, day):
    return [dt.date.min, day.replace(month=1,day=1),day.replace(day=1),
            day-dt.timedelta(days=day.weekday())][index].isoformat()


def write(path,data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
    tmp.replace(path)


def describe(exc):
    # Не выводим ключи, содержимое сеанса или полный ответ сервера.
    if isinstance(exc,HTTPError):
        code=""
        try:
            result=json.loads(exc.read(8192))
            tag=result.get("error_code") or result.get("code")
            if isinstance(tag,str) and re.fullmatch(r"[a-zA-Z0-9_]{2,48}",tag):
                code=" · "+tag
        except Exception:
            pass
        return f"HTTP {exc.code}"+code
    cause=getattr(exc,"reason",exc)
    if isinstance(cause,ssl.SSLCertVerificationError):
        return "ошибка проверки сертификата TLS"
    if isinstance(cause,ssl.SSLError):
        return "ошибка TLS"
    if isinstance(cause,socket.gaierror):
        return "DNS не нашёл адрес сервера"
    if isinstance(cause,TimeoutError):
        return "истекло время ожидания"
    if isinstance(cause,(ConnectionError,http.client.IncompleteRead)):
        return "соединение прервано"
    if isinstance(exc,json.JSONDecodeError):
        return "ошибка формата JSON"
    if isinstance(exc,PermissionError):
        return "отказано в доступе"
    if isinstance(exc,KeyError):
        return "неполные данные сеанса"
    number=getattr(cause,"winerror",None) or getattr(cause,"errno",None)
    return type(cause).__name__+(f" ({number})" if number else "")


class Scores:
    def __init__(self):
        HOME.mkdir(exist_ok=True,parents=True)
        self.db = sqlite3.connect(HOME/"records.db")
        self.db.execute("""create table if not exists runs (
            at text, mode integer, score integer, nick text, country text)""")
        self.profile = HOME/"player.json"
        self.nick,self.country = "", "RU"
        if self.profile.exists():
            p=json.loads(self.profile.read_text(encoding="utf8"))
            self.nick,self.country=p["nick"],p["country"]
        self.cfg=json.loads((BASE/"online.json").read_text(encoding="utf8"))
        self.online=bool(re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co",self.cfg["url"])
                         and self.cfg["key"].startswith("sb_publishable_"))
        self.session = HOME/("session-"+self.cfg["url"].split("/")[-1]+".json")
        self.jobs,self.results=queue.Queue(),queue.Queue()
        self.status="Мировой рейтинг отключён" if not self.online else "Для отправки сохрани профиль"
        if self.online and self.nick:
            self.status="Профиль сохранён · сыграй на время"
        self.worker=threading.Thread(target=self.work,daemon=True)
        self.worker.start()

    def save_profile(self,nick,country):
        if not re.fullmatch(NICK,nick) or country not in CODES:
            raise ValueError()
        write(self.profile,dict(nick=nick,country=country))
        self.nick,self.country=nick,country
        if self.online:
            self.status="Профиль сохранён · сыграй на время"

    def record(self,level,score,ms):
        if not score or level not in MODES:
            return
        mode=MODES.index(level)+1
        now=dt.datetime.now(dt.timezone.utc).isoformat()
        with self.db:
            self.db.execute("insert into runs values(?,?,?,?,?)",
                            (now,mode,score,self.nick or "Гость",self.country))
        if self.online and self.nick:
            self.status="Отправка результата…"
            self.jobs.put(("submit",dict(p_mode=mode,p_score=score,p_ms=ms,
                                        p_nick=self.nick,p_country=self.country),None))

    def local(self,mode,period):
        day=dt.datetime.now(dt.timezone.utc).date()
        rows=self.db.execute("""select * from runs where mode=? and at>=?
            order by score desc, at limit 100""",(mode,start(period,day)))
        return [dict(achieved=a,nick=n,country=c,score=s) for a,_,s,n,c in rows]

    def request(self,path,payload,token=None):
        headers={"apikey":self.cfg["key"],"Content-Type":"application/json"}
        if token:
            headers["Authorization"]="Bearer "+token
        req=Request(self.cfg["url"]+path,json.dumps(payload).encode(),headers)
        with urlopen(req,timeout=20) as response:
            return json.loads(response.read() or b"null")

    def login(self):
        self.stage="Чтение сеанса"
        old=json.loads(self.session.read_text(encoding="utf-8-sig")) if self.session.exists() else {}
        if old.get("until",0)>time.time()+60:
            return old["token"]
        if old:
            self.stage="Продление сеанса"
            data=self.request("/auth/v1/token?grant_type=refresh_token",dict(refresh_token=old["refresh"]))
        else:
            self.stage="Анонимный вход"
            self.status="Вход в Supabase…"
            data=self.request("/auth/v1/signup",{"data":{}})
        if not isinstance(data,dict) or not data.get("access_token") or not data.get("refresh_token"):
            raise KeyError("session")
        self.stage="Сохранение сеанса"
        write(self.session,dict(token=data["access_token"],refresh=data["refresh_token"],
                                until=time.time()+int(data.get("expires_in",3600))))
        return data["access_token"]

    def work(self):
        while True:
            kind,args,callback=self.jobs.get()
            rows,error=None,""
            self.stage="Вход" if kind=="submit" else "Чтение рейтинга"
            try:
                token=self.login() if kind=="submit" else None
                if kind=="submit":
                    self.stage="Запись результата"
                    self.status="Отправка результата…"
                for attempt in range(2):
                    try:
                        rows=self.request("/rest/v1/rpc/nr_"+kind,args,token)
                        break
                    except Exception as exc:
                        cause=getattr(exc,"reason",exc)
                        if attempt or not isinstance(cause,(TimeoutError,ConnectionError,http.client.IncompleteRead)):
                            raise
                        time.sleep(.5)
                if (kind=="submit" and rows is not True) or (kind=="board" and not isinstance(rows,list)):
                    rows=None
                    error=self.stage+" · неожиданный ответ"
            except Exception as exc:
                error=self.stage+" · "+describe(exc)
            if kind=="submit":
                self.status=(error+" · только локально") if error else "Результат принят сервером"
            if callback:
                self.results.put((callback,rows,error))
            self.jobs.task_done()

    def poll(self):
        while not self.results.empty():
            cb,rows,error=self.results.get_nowait()
            cb(rows,error)
