# Pong

I made this when I was 12. It was one of my first real projects, in my first programming language, Python. Years later it got a second version, with a computer opponent, and it still uses nothing but what comes with Python.

| Menu | Match |
| --- | --- |
| ![The menu](docs/menu.png) | ![A match with an extra on the field](docs/extras.png) |

## Play

You need Python 3.8 or newer with Tkinter, which the Python installers for Windows and macOS include. On Debian or Ubuntu, run `sudo apt install python3-tk`.

```bash
git clone https://github.com/Luppole/pong.git
cd pong
python main.py
```

The first to 7 points wins. For a longer match, run `python main.py --points 11`.

| Key | What it does |
| --- | --- |
| `1` `2` `3` | Play against the computer: easy, medium or hard |
| `4` | Play with two people |
| `5` | Extras on or off |
| `W` `S` | Move the left paddle |
| `↑` `↓` | Move the right paddle, or yours against the computer |
| `Space` | Pause |
| `Esc` | Back to the menu |

## Extras

Now and then something floats over the field. Hit the ball through it and it's yours.

| Extra | What it does |
| --- | --- |
| `+` grow | Your paddle is longer for 8 seconds |
| `-` shrink | The other paddle is shorter for 8 seconds |
| `!` rocket | The ball flies off one and a half times as fast |
| `]` shield | A wall behind you saves one miss |

The menu remembers how often you won at each level, and your longest rally. They are kept in `.pong.json` in your home folder.

## How it works

- **The angle depends on where you hit.** The edge of the paddle sends the ball off steeply, and the middle sends it straight back.
- **Rallies speed up.** Each hit makes the ball 6% faster, up to a limit.
- **The computer plays fair.** It moves its paddle at your speed. The levels change how late it reacts and how far off it guesses.

| File | What is in it |
| --- | --- |
| `game.py` | The rules, with no drawing code |
| `computer.py` | The computer player |
| `extras.py` | The extras, also with no drawing code |
| `records.py` | Saves your wins and longest rally |
| `main.py` | The window, the keys and the game loop |
| `ball.py`, `paddle.py`, `scoreboard.py`, `extrasview.py` | Drawing with `turtle` |

Run the tests with `python -m unittest discover tests`.

The first version is still in the [history](https://github.com/Luppole/pong/commits/main).
