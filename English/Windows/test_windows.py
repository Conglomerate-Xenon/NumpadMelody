"""Проверка окон на Windows в изолированном локальном каталоге."""
import os
import runpy
import tempfile
import tkinter as tk
with tempfile.TemporaryDirectory() as temp:
    os.environ["LOCALAPPDATA"]=temp
    m=runpy.run_path("NumpadMelody.pyw")
    root=tk.Tk()
    errors=[]
    root.report_callback_exception=lambda *e: errors.append(e)
    import scores
    store=scores.Scores()
    store.online=False
    scores.Scores=lambda:store
    game=m["Game"](root)
    root.update()
    assert game.board.winfo_viewable() and game.options.winfo_viewable()
    assert root.grab_current() is None
    game.skip()
    root.update()
    for panel,restore in [(game.board,game.ranking),(game.options,game.settings)]:
        panel.iconify()
        root.update()
        assert panel.state()=="iconic"
        restore()
        root.update()
        assert panel.state()=="normal"
    game.help_window()
    root.update()
    assert game.dialog.winfo_exists()
    root.tk.call(game.dialog.protocol("WM_DELETE_WINDOW"))
    from unittest.mock import patch
    game.mode="Easy"
    game.ask=True
    with patch.dict(game.lose.__globals__, ask_play_again=lambda *args: False):
        for use_mouse in (True,False):
            game.lose("Error")
            root.update()
            assert game.play_button.winfo_ismapped()
            if use_mouse:
                game.play_button.invoke()
            else:
                from types import SimpleNamespace
                game.press(SimpleNamespace(keycode=32))
            root.update()
            assert not game.paused and not game.play_button.winfo_ismapped()
    game.close()
    assert not errors,errors
