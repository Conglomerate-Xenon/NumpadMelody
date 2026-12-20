"""Без сети, реального профиля и звука. python test_game.py"""
import datetime
import json
import runpy
import tempfile
from pathlib import Path
from unittest.mock import MagicMock
from types import SimpleNamespace
import scores

assert len(scores.CODES)==249
for c in scores.CODES:
    assert (scores.BASE/"flags"/(c+".png")).exists()
assert scores.start(3,datetime.date(2026,1,1))=="2025-12-29"
assert scores.start(2,datetime.date(2026,1,1))=="2026-01-01"
assert scores.start(1,datetime.date(2026,12,17))=="2026-01-01"
cfg=json.loads((scores.BASE/"online.json").read_text())
assert not cfg["key"] or cfg["key"].startswith("sb_publishable_")
assert bool(cfg["key"])==bool(cfg["url"])
G=runpy.run_path("game.py")["Game"]
g=G.__init__.__globals__
g.update(work_area=lambda:(0,0,1366,768),num_lock=MagicMock(return_value=True),config=lambda:{},
         tk=MagicMock(),ttk=MagicMock(),Music=MagicMock(),Banner=MagicMock(),messagebox=MagicMock(),ask_play_again=MagicMock())
with tempfile.TemporaryDirectory() as tmp:
    scores.HOME=Path(tmp)
    g["tk"].Toplevel.side_effect=lambda *a:MagicMock(winfo_reqwidth=MagicMock(return_value=415),winfo_reqheight=MagicMock(return_value=470),winfo_screenheight=MagicMock(return_value=768))
    g["ttk"].Combobox.return_value.current.return_value=1
    original=scores.Scores
    db=original()
    db.online=False
    scores.Scores=lambda:db
    game=G(MagicMock())
    scores.Scores=original
    assert game.board is not game.options and game.dialog is None
    board,options=game.board,game.options
    game.ranking()
    game.settings()
    assert game.board is board and game.options is options
    board.deiconify.assert_called()
    options.deiconify.assert_called()
    board.grab_set.assert_not_called()
    options.grab_set.assert_not_called()
    assert game.splash is not None
    game.tick()
    assert game.deadline is None
    game.skip()
    game.db.online=False
    game.canvas.coords.return_value=(90,90)
    game.settings=MagicMock()
    def press(n):
        game.press(SimpleNamespace(keysym="KP_"+str(n)))
        game.held.clear()
    game.db.save_profile("Player","RU")
    for mode,name in enumerate(scores.MODES,1):
        game.mode=name
        game.ask=False
        game.restart()
        for i in range(10):
            press(game.target)
        assert game.hits==10
        press(1 if game.target!=1 else 2)
        assert not game.paused and not game.hits
        for period in range(4):
            assert game.db.local(mode,period)[0]["score"]==10
        game.ask=True
        g["ask_play_again"].return_value=False
        game.target=6
        press(6)
        press(6)
        press(6)
        assert game.hits==0 and game.target==6 and not game.pending
        game.settings.assert_called()
        game.target=4
        press(6)
        game.commit_six()
        assert game.paused
        game.play_button.place.assert_called()
        game.press(SimpleNamespace(keysym="space"))
        game.held.clear()
        assert not game.paused and not game.hits
        press(game.target)
        game.expire(game.deadline)
        assert game.paused
        game.play_again()
        assert not game.paused and not game.streak
        game.play_button.place_forget.assert_called()
        g["ask_play_again"].return_value=True
        press(0)
        assert not game.paused
    game.mode="Practice"
    game.effects=True
    game.external=False
    press(0)
    assert game.errors==1 and not game.paused
    # X11 events can be delivered in batches when the guest is busy.
    game.mode="Practice"
    game.effects=True
    game.external=False
    game.restart()
    game.held.clear()
    def event(n,stamp):
        return SimpleNamespace(keysym="KP_"+str(n),keycode=80+n,time=stamp)
    seq=[2,5,8,2,9,4,8,5,2,7]*100
    for i,n in enumerate(seq):
        game.target=n
        game.press(event(n,100*i+100))
        game.key_up(event(n,100*i+145))
        assert game.hits==i+1, (i+1,game.hits)
    game.target=7
    game.press(event(7,100*(len(seq)-1)+145))
    assert game.hits==len(seq)
    game.banner.show.assert_not_called()
    game.key_up(event(7,100200))
    game.press(event(7,100202))
    assert game.hits==len(seq)+1
    game.key_up(event(7,100212))
    print("Batched keypad input passed",game.hits)
    game.target=3
    game.press(event(3,101100))
    game.target=3
    game.key_since[83]-=1
    bits=bytearray(32)
    bits[83//8]=1<<(83%8)
    g["num_lock"].down.return_value=bytes(bits)
    game.unstuck()
    assert 99 in game.held
    g["num_lock"].down.return_value=bytes(32)
    game.unstuck()
    assert 99 not in game.held
    before=game.hits
    game.press(event(3,102100))
    assert game.hits==before+1
    game.refocus(SimpleNamespace(y=100))
    assert not game.held and game.hits==before+1
    print("Lost key-up recovery passed")
    game.db.db.close()
print("NumpadMelody tests passed")
with tempfile.TemporaryDirectory() as tmp:
    scores.HOME=Path(tmp)
    db=scores.Scores()
    db.online=True
    calls=[]
    def mock(path,args,token=None):
        calls.append((path,args,token))
        if path=="/auth/v1/signup":
            return dict(access_token="fake",refresh_token="fake2",expires_in=3600)
        return True
    db.request=mock
    db.save_profile("Player","RU")
    db.record("Medium",5,2100)
    db.record("Hard",4,1500)
    db.jobs.join()
    assert len(calls)==3 and calls[1][2]=="fake" and calls[2][1]["p_mode"]==3
    assert len(db.local(3,0))==1
    db.db.close()
print("Simulated API passed")

from linux_io import translate
for n in range(10):
    assert translate(SimpleNamespace(keysym=str(n))) is None
    assert translate(SimpleNamespace(keysym="KP_"+str(n)))==96+n
for key in ["KP_End","KP_Insert","KP_Up","Home","a","b","c","d","e","f","g","h","i"]:
    assert translate(SimpleNamespace(keysym=key)) is None
for name,number in [("F1",112),("F2",113),("F3",114),("space",32)]:
    assert translate(SimpleNamespace(keysym=name))==number
print("Linux keypad mapping passed")
