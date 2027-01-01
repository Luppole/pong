"""Pong, drawn with Python's own turtle module. Run: python main.py"""
import argparse
import time
from tkinter import TclError
from turtle import Screen, TurtleGraphicsError

from ball import BallView
from computer import LEVELS, Computer
from game import HEIGHT, WIDTH, Match
from paddle import PaddleView
from scoreboard import Net, Scoreboard

FRAME_MS = 16
LONGEST_STEP = 0.05  # after a hiccup, don't let the ball leap across the screen


class Game:
    def __init__(self, win_score):
        self.screen = Screen()
        self.screen.setup(width=WIDTH, height=HEIGHT)
        self.screen.bgcolor("black")
        self.screen.title("Pong")
        self.screen.tracer(0)

        self.net = Net(HEIGHT)
        self.match = Match(win_score)
        self.views = [
            (PaddleView("deep sky blue"), self.match.left),
            (PaddleView("tomato"), self.match.right),
        ]
        self.ball = BallView()
        self.board = Scoreboard()
        self.computer = None
        self.state = "menu"
        self.held = {}
        self.last = time.perf_counter()
        self.bind_keys()

    def bind_keys(self):
        self.hold("w", self.match.left, 1)
        self.hold("s", self.match.left, -1)
        self.hold("Up", self.match.right, 1)
        self.hold("Down", self.match.right, -1)
        for key, level in zip("123", LEVELS):
            self.screen.onkey(lambda level=level: self.start(level), key)
        self.screen.onkey(lambda: self.start(None), "4")
        self.screen.onkey(self.toggle_pause, "space")
        self.screen.onkey(self.menu, "Escape")
        self.screen.listen()

    def hold(self, key, paddle, direction):
        """Move while the key is down, instead of one step for each press."""

        def press():
            self.held[key] = (paddle, direction)

        def release():
            self.held.pop(key, None)

        for name in {key, key.upper() if len(key) == 1 else key}:
            self.screen.onkeypress(press, name)
            self.screen.onkeyrelease(release, name)

    def start(self, level):
        if self.state not in ("menu", "over"):
            return
        self.match.reset()
        # Against the computer you are on the left, and both sets of keys move you.
        self.computer = Computer(self.match.right, level) if level else None
        self.state = "play"

    def menu(self):
        self.state = "menu"

    def toggle_pause(self):
        if self.state in ("play", "paused"):
            self.state = "paused" if self.state == "play" else "play"

    def move_paddles(self):
        match = self.match
        match.left.direction = match.right.direction = 0
        for paddle, direction in self.held.values():
            (match.left if self.computer else paddle).direction = direction
        if self.computer:
            self.computer.update(match.ball)

    def step(self, dt):
        if self.state == "play":
            self.move_paddles()
            self.match.update(dt)
            if self.match.winner:
                self.state = "over"

    def draw(self):
        for view, paddle in self.views:
            view.show_at(paddle)
        self.ball.show_at(self.match.ball)
        # The net would run through the text, so it only shows during play.
        self.net.show(self.state == "play")
        if self.state in ("menu", "over"):
            self.ball.hideturtle()
        else:
            self.ball.showturtle()

        score = (self.match.left_score, self.match.right_score)
        if self.state == "menu":
            self.board.show(None, None, "PONG", (
                "1  Easy    2  Medium    3  Hard", "4  Two players", "",
                "Left: W and S    Right: arrow keys", "Space: pause    Esc: menu"))
        elif self.state == "paused":
            self.board.show(*score, "PAUSED", ("Space to go on", "Esc for the menu"))
        elif self.state == "over":
            self.board.show(*score, self.result(), (
                f"Longest rally: {self.match.longest_rally}", "",
                "1  Easy    2  Medium    3  Hard", "4  Two players"))
        else:
            self.board.show(*score)
        self.screen.update()

    def result(self):
        left_won = self.match.winner == "left"
        if self.computer:
            return "YOU WIN" if left_won else "COMPUTER WINS"
        return "LEFT WINS" if left_won else "RIGHT WINS"

    def frame(self):
        now = time.perf_counter()
        self.step(min(now - self.last, LONGEST_STEP))
        self.last = now
        self.draw()
        self.screen.ontimer(self.frame, FRAME_MS)

    def run(self):
        self.frame()
        self.screen.mainloop()


def main():
    parser = argparse.ArgumentParser(description="Pong for one or two players.")
    parser.add_argument("--points", type=int, default=7, help="points to win a match (default 7)")
    args = parser.parse_args()
    if args.points < 1:
        parser.error("--points must be 1 or more")
    try:
        Game(args.points).run()
    except (TclError, TurtleGraphicsError):
        pass  # the window was closed


if __name__ == "__main__":
    main()
