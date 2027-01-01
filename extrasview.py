from turtle import Turtle

from extras import KINDS, RADIUS
from game import GOAL_X, HEIGHT

LOOKS = {
    "grow": ("lime green", "+"),
    "shrink": ("orchid", "-"),
    "rocket": ("orange", "!"),
    "shield": ("gold", "]"),
}


class ExtrasView(Turtle):
    """Draws the extra on the field, the shields, and what was just collected."""

    def __init__(self):
        super().__init__()
        self.hideturtle()
        self.penup()
        self.shown = None

    def show(self, extras, collected):
        """`extras` is None to show nothing. `collected` is a kind or None."""
        match = extras.match if extras else None
        shown = extras and (extras.kind, extras.x, extras.y, match.left.shield,
                            match.right.shield, collected)
        if shown == self.shown:
            return
        self.shown = shown
        self.clear()
        if not extras:
            return
        if extras.kind:
            self.draw(extras)
        for paddle, side in ((match.left, -1), (match.right, 1)):
            if paddle.shield:
                self.wall(side * (GOAL_X + 4))
        if collected:
            self.color(LOOKS[collected][0])
            self.goto(0, -HEIGHT / 2 + 30)
            self.write(f"{collected}: {KINDS[collected]}", align="center",
                       font=("Courier", 14, "bold"))

    def draw(self, extras):
        color, sign = LOOKS[extras.kind]
        self.color(color)
        self.pensize(3)
        self.goto(extras.x, extras.y - RADIUS)
        self.setheading(0)
        self.pendown()
        self.circle(RADIUS)
        self.penup()
        self.goto(extras.x, extras.y - 17)
        self.write(sign, align="center", font=("Courier", 22, "bold"))

    def wall(self, x):
        self.color(LOOKS["shield"][0])
        self.pensize(6)
        self.goto(x, -HEIGHT / 2)
        self.pendown()
        self.goto(x, HEIGHT / 2)
        self.penup()
