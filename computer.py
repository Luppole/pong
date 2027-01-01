"""The computer player. It can only move its paddle as fast as a person can."""
import random

from game import WALL_Y

# How far from the net it starts to react, and how badly it can misjudge the ball.
LEVELS = {
    "easy": {"sees_from": 120, "error": 70},
    "medium": {"sees_from": -60, "error": 48},
    "hard": {"sees_from": -400, "error": 50},
}


def landing_y(ball, x):
    """The height at which the ball reaches `x`, with the bounces off the walls."""
    if ball.dx == 0:
        return ball.y
    y = ball.y + ball.dy * (x - ball.x) / ball.dx
    span = 2 * WALL_Y
    y = (y + WALL_Y) % (2 * span)
    return (y if y <= span else 2 * span - y) - WALL_Y


class Computer:
    def __init__(self, paddle, level="medium", rng=random):
        self.paddle = paddle
        self.level = LEVELS[level]
        self.rng = rng
        self.error = 0
        self.coming = False

    def update(self, ball):
        side = 1 if self.paddle.x > 0 else -1
        coming = ball.dx * side > 0
        if coming and not self.coming:
            self.error = self.rng.uniform(-1, 1) * self.level["error"]
        self.coming = coming

        if coming and ball.x * side > self.level["sees_from"]:
            target = landing_y(ball, self.paddle.x) + self.error
        elif coming:
            return
        else:
            target = 0  # back to the middle while the ball is away
        gap = target - self.paddle.y
        self.paddle.direction = 0 if abs(gap) < 12 else (1 if gap > 0 else -1)
