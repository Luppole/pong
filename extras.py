"""Extras: things that float over the field and help whoever hits the ball through them."""
import math
import random

from game import BALL_RADIUS, PADDLE_HEIGHT

RADIUS = 22
LASTS = 8  # seconds a changed paddle stays changed
GAP = 4  # seconds of play before the next one appears
ROCKET = 1.5

KINDS = {
    "grow": "your paddle is longer",
    "shrink": "the other paddle is shorter",
    "rocket": "the ball flies off faster",
    "shield": "a wall behind you saves one miss",
}


class Extras:
    """At most one on the field at a time. `update` runs after the match has moved on."""

    def __init__(self, match, rng=random):
        self.match = match
        self.rng = rng
        self.clear()

    def clear(self):
        self.kind = None
        self.x = self.y = 0
        self.wait = GAP
        self.changed = {}  # paddle: seconds until it is its old size again
        for paddle in (self.match.left, self.match.right):
            paddle.height = PADDLE_HEIGHT
            paddle.shield = False

    def update(self, dt):
        """Returns the kind that was just collected, or None."""
        for paddle in list(self.changed):
            self.changed[paddle] -= dt
            if self.changed[paddle] <= 0:
                del self.changed[paddle]
                paddle.height = PADDLE_HEIGHT
        if self.match.wait > 0:
            return None
        if self.kind is None:
            self.wait -= dt
            if self.wait <= 0:
                self.place()
            return None
        ball, player = self.match.ball, self.match.last_hit
        # Before the first hit the ball belongs to nobody.
        if player and math.hypot(ball.x - self.x, ball.y - self.y) <= RADIUS + BALL_RADIUS:
            kind, self.kind, self.wait = self.kind, None, GAP
            self.give(kind, player)
            return kind
        return None

    def place(self):
        self.kind = self.rng.choice(list(KINDS))
        self.x = self.rng.uniform(-180, 180)
        self.y = self.rng.uniform(-200, 200)

    def give(self, kind, player):
        match = self.match
        if kind == "grow":
            self.resize(player, 1.6)
        elif kind == "shrink":
            self.resize(match.right if player is match.left else match.left, 0.6)
        elif kind == "rocket":
            match.ball.faster(ROCKET)
        elif kind == "shield":
            player.shield = True

    def resize(self, paddle, factor):
        paddle.height = PADDLE_HEIGHT * factor
        self.changed[paddle] = LASTS
