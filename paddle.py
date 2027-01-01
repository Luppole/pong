from turtle import Turtle


class PaddleView(Turtle):
    """Draws a paddle."""

    def __init__(self, color):
        super().__init__(shape="square")
        self.color(color)
        self.shapesize(stretch_wid=5, stretch_len=1)
        self.penup()

    def show_at(self, paddle):
        self.goto(paddle.x, paddle.y)
