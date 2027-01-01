from turtle import Turtle


class Scoreboard(Turtle):
    """Writes the score, and a message in the middle when there is one."""

    def __init__(self):
        super().__init__()
        self.color("white")
        self.penup()
        self.hideturtle()
        self.shown = None

    def show(self, left, right, title="", lines=()):
        shown = (left, right, title, tuple(lines))
        if shown == self.shown:
            return
        self.shown = shown
        self.clear()
        if left is not None:
            self.text(-100, 180, left, 72)
            self.text(100, 180, right, 72)
        if title:
            self.text(0, 60, title, 40)
        for i, line in enumerate(lines):
            self.text(0, -10 - i * 34, line, 16)

    def text(self, x, y, text, size):
        self.goto(x, y)
        self.write(text, align="center", font=("Courier", size, "bold"))


class Net(Turtle):
    """The dashed line down the middle."""

    def __init__(self, height):
        super().__init__()
        self.hideturtle()
        self.penup()
        self.color("gray35")
        self.pensize(4)
        self.height = height
        self.visible = False

    def show(self, visible):
        if visible == self.visible:
            return
        self.visible = visible
        self.clear()
        if not visible:
            return
        self.goto(0, self.height / 2)
        self.setheading(270)
        for _ in range(self.height // 40):
            self.pendown()
            self.forward(20)
            self.penup()
            self.forward(20)
