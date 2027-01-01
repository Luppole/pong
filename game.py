"""The rules of Pong, with no drawing code, so they can be tested on their own."""
import math
import random

WIDTH, HEIGHT = 800, 600
WALL_Y = HEIGHT / 2 - 20
GOAL_X = WIDTH / 2 - 10
PADDLE_X = WIDTH / 2 - 50
PADDLE_HEIGHT = 100
PADDLE_SPEED = 420
BALL_RADIUS = 10
START_SPEED = 330
SPEED_UP = 1.06
MAX_SPEED = 900
MAX_ANGLE = math.radians(55)
SERVE_DELAY = 0.8


class Paddle:
    def __init__(self, x):
        self.x = x
        self.y = 0
        self.direction = 0  # 1 up, -1 down, 0 still
        self.height = PADDLE_HEIGHT
        self.shield = False  # a wall behind it that saves one miss

    def move(self, dt):
        limit = HEIGHT / 2 - self.height / 2
        self.y = max(-limit, min(limit, self.y + self.direction * PADDLE_SPEED * dt))


class Ball:
    def __init__(self):
        self.x = self.y = 0
        self.dx = self.dy = 0

    @property
    def speed(self):
        return math.hypot(self.dx, self.dy)

    def faster(self, factor):
        factor = min(factor, MAX_SPEED / self.speed)
        self.dx *= factor
        self.dy *= factor

    def serve(self, towards, rng=random):
        """Put the ball in the middle, heading to the left (-1) or right (1)."""
        angle = rng.uniform(-0.4, 0.4)
        self.x = self.y = 0
        self.dx = towards * START_SPEED * math.cos(angle)
        self.dy = START_SPEED * math.sin(angle)


class Match:
    """One match between two paddles. `update` moves everything on by `dt` seconds."""

    def __init__(self, win_score=7, rng=random):
        self.win_score = win_score
        self.rng = rng
        self.left = Paddle(-PADDLE_X)
        self.right = Paddle(PADDLE_X)
        self.ball = Ball()
        self.reset()

    def reset(self):
        self.left_score = self.right_score = 0
        self.longest_rally = 0
        self.left.y = self.right.y = 0
        self._next_serve(self.rng.choice((-1, 1)))

    def _next_serve(self, towards):
        self.rally = 0
        self.last_hit = None
        self.wait = SERVE_DELAY
        self.ball.serve(towards, self.rng)

    @property
    def winner(self):
        if self.left_score >= self.win_score:
            return "left"
        if self.right_score >= self.win_score:
            return "right"
        return None

    def update(self, dt):
        """Returns what happened: "wall", "paddle", "shield", "point", or None."""
        if self.winner:
            return None
        self.left.move(dt)
        self.right.move(dt)
        if self.wait > 0:
            self.wait -= dt
            return None

        ball = self.ball
        old_x, old_y = ball.x, ball.y
        ball.x += ball.dx * dt
        ball.y += ball.dy * dt

        event = None
        # Only turn the ball back when it is heading for the wall, or it can stick there.
        if abs(ball.y) > WALL_Y and ball.y * ball.dy > 0:
            ball.y = math.copysign(WALL_Y, ball.y)
            ball.dy = -ball.dy
            event = "wall"

        paddle = self.right if ball.dx > 0 else self.left
        if self._crossed(paddle, old_x, old_y):
            self._bounce(paddle)
            return "paddle"

        if abs(ball.x) > GOAL_X:
            if paddle.shield:
                paddle.shield = False
                ball.x = math.copysign(GOAL_X, ball.x)
                ball.dx = -ball.dx
                self.last_hit = paddle
                return "shield"
            if ball.x > 0:
                self.left_score += 1
            else:
                self.right_score += 1
            # The player who lost the point receives the next ball.
            self._next_serve(1 if ball.x > 0 else -1)
            return "point"
        return event

    def _crossed(self, paddle, old_x, old_y):
        """Did the ball pass the paddle's face this step? Checks the whole path, so a
        fast ball can't jump through the paddle between two frames."""
        ball = self.ball
        side = 1 if paddle.x > 0 else -1
        face = abs(paddle.x) - 10 - BALL_RADIUS
        before, after = old_x * side, ball.x * side
        if not before <= face < after:
            return False
        part = (face - before) / (after - before)
        y = old_y + (ball.y - old_y) * part
        return abs(y - paddle.y) <= paddle.height / 2 + BALL_RADIUS

    def _bounce(self, paddle):
        """Where the ball hits the paddle decides the angle it leaves at."""
        ball = self.ball
        side = 1 if paddle.x > 0 else -1
        offset = (ball.y - paddle.y) / (paddle.height / 2 + BALL_RADIUS)
        angle = max(-1, min(1, offset)) * MAX_ANGLE
        speed = min(MAX_SPEED, ball.speed * SPEED_UP)
        ball.x = side * (abs(paddle.x) - 10 - BALL_RADIUS)
        ball.dx = -side * speed * math.cos(angle)
        ball.dy = speed * math.sin(angle)
        self.last_hit = paddle
        self.rally += 1
        self.longest_rally = max(self.longest_rally, self.rally)
