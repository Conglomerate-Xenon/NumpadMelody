"""Запуск теста в отдельном временном профиле, без запросов к серверу."""
import os
import tempfile
import tkinter as tk
from unittest.mock import patch
from types import SimpleNamespace
with tempfile.TemporaryDirectory() as temp:
    os.environ["XDG_DATA_HOME"]=temp
    os.environ["SDL_AUDIODRIVER"]="dummy"
    import game
    import scores
    store=scores.Scores()
    store.online=False
    game.window=root=tk.Tk()
    errors=[]
    root.report_callback_exception=lambda *e: errors.append(e)
    with patch.object(scores,"Scores",return_value=store):
        app=game.Game(root)
    root.update()
    assert app.options.winfo_viewable() and app.board.winfo_viewable()
    assert app.splash is not None
    app.skip()
    root.update()
    with patch.object(game,"num_lock",return_value=True):
        app.enabled=True
        app.target=5
        app.press(SimpleNamespace(keysym="5"))
        assert app.hits==0
        app.press(SimpleNamespace(keysym="KP_5"))
        assert app.hits==1
        app.banner.show(2,"Double Tap")
        root.update()
        app.banner.hide()
        app.help_window()
        root.update()
        link=next(b for b in app.dialog.winfo_children()
                  if isinstance(b,tk.Button) and "on X" in b["text"])
        with patch.object(game.webbrowser,"open",return_value=True) as browser:
            link.invoke()
            browser.assert_called_once_with("https://x.com/xenon_corp5")
        root.tk.call(app.dialog.protocol("WM_DELETE_WINDOW"))
        app.mode="Easy"
        app.ask=True
        def respond(answer):
            window=root.grab_current()
            if window is None:
                root.after(10,respond,answer)
                return
            buttons={b["text"]: b for row in window.winfo_children()
                     for b in row.winfo_children() if isinstance(b,tk.Button)}
            assert set(buttons)=={"Yes","No"}
            buttons[answer].invoke()
        root.after(20,respond,"Yes")
        app.lose("Wrong key")
        assert not app.paused
        root.after(20,respond,"No")
        app.lose("Time's up!")
        root.update()
        assert app.play_button.winfo_ismapped()
        app.play_button.invoke()
        assert not app.paused
    app.close()
    assert not errors,errors
print("GUI test passed")
