from turtle import Turtle


class BallView(Turtle):
    """Draws the ball."""

    def __init__(self):
        super().__init__(shape="circle")
        self.color("white")
        self.penup()

    def show_at(self, ball):
        self.goto(ball.x, ball.y)
