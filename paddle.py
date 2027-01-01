from turtle import Turtle


class PaddleView(Turtle):
    """Draws a paddle."""

    def __init__(self, color):
        super().__init__(shape="square")
        self.color(color)
        self.penup()

    def show_at(self, paddle):
        self.shapesize(stretch_wid=paddle.height / 20, stretch_len=1)
        self.goto(paddle.x, paddle.y)
