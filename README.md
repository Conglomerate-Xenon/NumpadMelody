# 🎹 Numpad Melody — Ranked Battle

**9 клавиш. Одна мелодия. Общий мировой рейтинг.**  
**9 keys. One melody. One global leaderboard.**

[Русский](#русский) · [English](#english) · [X (EN)](https://x.com/xenon_corp5) · [Telegram (RU)](https://t.me/+DBso6gCF85sxYjVi) · [Release 1.6.1](https://github.com/Conglomerate-Xenon/NumpadMelody/releases/tag/v1.6.1)

**[Source Available · Лицензия / License](LICENSE.md)**

Играй, изучай код, изменяй игру и делись копиями бесплатно в некоммерческих целях с указанием автора и сохранением лицензии. Для коммерческого использования нужен [отдельный письменный договор](https://github.com/Conglomerate-Xenon/NumpadMelody/issues/new).

Play, study, modify and share the game free of charge for noncommercial purposes. Credit the author and include the license. Commercial use requires a [separate written agreement](https://github.com/Conglomerate-Xenon/NumpadMelody/issues/new).

| Платформа / Platform | Русская версия | English edition |
|---|---|---|
| Windows x64 | [Скачать EXE](https://github.com/Conglomerate-Xenon/NumpadMelody/releases/download/v1.6.1/NumpadMelody.exe) | [Download EXE](https://github.com/Conglomerate-Xenon/NumpadMelody/releases/download/v1.6.1/NumpadMelody_EN_fix2.exe) |
| Linux Mint, Ubuntu, Debian | [Скачать DEB](https://github.com/Conglomerate-Xenon/NumpadMelody/releases/download/v1.6.1/numpad-melody_1.6.1-4_all.deb) | [Download DEB](https://github.com/Conglomerate-Xenon/NumpadMelody/releases/download/v1.6.1/numpad-melody-en_1.6.1-4.2_all.deb) |
| Linux Portable | [Скачать TAR.GZ](https://github.com/Conglomerate-Xenon/NumpadMelody/releases/download/v1.6.1/NumpadMelody_Linux_1.6.1-4.tar.gz) | [Download TAR.GZ](https://github.com/Conglomerate-Xenon/NumpadMelody/releases/download/v1.6.1/NumpadMelody_Linux_EN_fix2.tar.gz) |

## Русский

Сыграй мелодию на цифровом блоке клавиатуры. Каждое верное нажатие добавляет ноту. Какую серию ты сможешь собрать без ошибок?

**Windows** — запусти EXE. Установка и Python не нужны. Файлы без цифровой подписи.  
**Linux** — установи DEB или распакуй TAR.GZ и выполни `./run.sh` в папке игры. Нужен X11 или XWayland.

### Как играть

Включи Num Lock и щёлкни по игровому полю. Повторяй подсвеченные цифры на цифровом блоке.

| Режим | Время на клавишу |
|---|---|
| Тренировка | Без ограничения, вне рейтинга |
| Легко | 2 секунды |
| Средне | 1 секунда |
| Сложно | 0,5 секунды |

В игре на время ошибка или опоздание заканчивает серию. После ответа «Нет» нажми пробел в окне игры или кнопку «Начать заново». В настройках можно включить автоматический перезапуск, выключить музыку и изменить размер окна.

- **F1** открывает справку.
- **F2** открывает рейтинг и профиль.
- **F3** или быстрое **666** открывает настройки.
- **Esc** закрывает активное окно. Закрытие игрового поля завершает игру.

### Рейтинг и данные

Для участия сохрани ник и код страны в окне рейтинга. При первом положительном результате на время игра создаёт анонимный сеанс Supabase. На сервер уходят ник, страна, уровень, длительность и длина серии. В топе видны ник, флаг, счёт и дата. Не используй в нике личные данные. Можно играть без профиля и хранить результаты локально. При наличии подключения мировой список загружается даже без профиля.

На каждом уровне доступен топ-100 за текущую неделю с понедельника, месяц, год и всё время по UTC. При одинаковом счёте выше более ранняя серия. Вход привязан к локальному файлу сеанса. В Windows данные находятся в `%LOCALAPPDATA%\NumRush`, в Linux по умолчанию в `~/.local/share/numpad-melody`. Не передавай файлы сеанса другим людям. Отправка результатов при потере связи не гарантирована.

[Сборка из исходников и настройка собственного сервера](BUILD.md) · [Сведения о флагах](FLAGS-LICENSE.txt)

## English

Play a melody on your numeric keypad. Each correct key adds a note. How long can you keep the streak going?

**Windows** — run the unsigned EXE. No installation or Python required.  
**Linux** — install the DEB or extract the TAR.GZ and run `./run.sh` in the game folder. Requires X11 or XWayland. See [Linux dependencies](English/Linux/README.md).

### How to play

Turn on Num Lock, click the board and press the highlighted number on your keypad. The number row above the letters does not count.

| Mode | Time per key |
|---|---|
| Practice | Unlimited, unranked |
| Easy | 2 seconds |
| Medium | 1 second |
| Hard | 0.5 seconds |

In timed modes, a wrong key or a timeout ends your run. Press Space or click **Play Again** to restart. In Settings you can adjust the window size, mute the melody or skip the restart prompt.

- **F1** opens Help.
- **F2** opens the leaderboard and your profile.
- **F3** or three quick taps on **6** open Settings.
- **Esc** closes the active window. Closing the board quits the game.

### Leaderboard and privacy

Both editions share the same leaderboard. Save a nickname and country code to compete. Your first positive timed score creates an anonymous Supabase session. The game sends your nickname, country, difficulty, run duration and streak. Your name, flag, score and date appear publicly. Avoid personal details in your nickname.

Each difficulty has a top 100 for the current week (starting Monday), month, year and all time, in UTC. Earlier runs win ties. Without a profile, scores stay local, but the game still fetches the global leaderboard when online. Offline submissions may be lost.

Keep your session files private. The default data folders are `%LOCALAPPDATA%\NumRush` on Windows and `~/.local/share/numpad-melody` on Linux.

[Windows source](English/Windows) · [Linux source](English/Linux) · [Build instructions](English/README.txt) · [Flag credits](FLAGS-LICENSE.txt)
