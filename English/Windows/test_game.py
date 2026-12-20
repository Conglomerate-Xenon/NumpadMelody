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
G=runpy.run_path("NumpadMelody.pyw")["Game"]
g=G.__init__.__globals__
g.update(work_area=lambda:(0,0,1366,768),num_lock=lambda:True,config=lambda:{},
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
        game.press(SimpleNamespace(keycode=96+n))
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
        game.press(SimpleNamespace(keycode=32))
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
    press(0)
    assert game.errors==1 and not game.paused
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
