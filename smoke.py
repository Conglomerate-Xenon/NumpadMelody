"""Проверка запуска EXE в отдельном временном профиле Windows."""
import os
from pathlib import Path
import tempfile
import subprocess
import time
import ctypes
from ctypes import wintypes

if os.getenv("GITHUB_ACTIONS")!="true":
    raise SystemExit("CI only")
with tempfile.TemporaryDirectory() as tmp:
    app = subprocess.Popen([str(Path("dist/NumpadMelody.exe").resolve())],
                           env=dict(os.environ,LOCALAPPDATA=tmp))
    try:
        user=ctypes.windll.user32
        cb=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
        @cb
        def visitor(hwnd,_):
            name=ctypes.create_unicode_buffer(512)
            user.GetWindowTextW(hwnd,name,512)
            if "Numpad Melody" in name.value and user.IsWindowVisible(hwnd):
                windows.append((hwnd,name.value))
            return True
        for _ in range(60):
            time.sleep(.5)
            if app.poll() is not None:
                raise RuntimeError("Unexpected exit")
            windows=[]
            user.EnumWindows(visitor,0)
            main=[w for w,title in windows if "ranked battle" in title and "|" in title]
            if main and len(windows)>=3:
                user.PostMessageW(wintypes.HWND(main[0]),0x10,0,0)
                assert app.wait(timeout=20)==0
                print("EXE startup passed")
                break
        else:
            raise RuntimeError("Game windows not found")
    finally:
        if app.poll() is None:
            subprocess.run(["taskkill","/PID",str(app.pid),"/T","/F"],check=False)
