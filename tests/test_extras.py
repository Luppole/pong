import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from computer import Computer
from extras import GAP, KINDS, LASTS, Extras
from game import GOAL_X, HEIGHT, MAX_SPEED, PADDLE_HEIGHT, Match

DT = 1 / 60


class ExtrasTest(unittest.TestCase):
    def setUp(self):
        self.match = Match(rng=random.Random(1))
        self.match.wait = 0
        self.extras = Extras(self.match, random.Random(1))

    def collect(self, kind, player):
        self.extras.kind, self.extras.x, self.extras.y = kind, 50, 50
        self.match.ball.x = self.match.ball.y = 50
        self.match.last_hit = player
        return self.extras.update(DT)

    def test_one_appears_after_a_while(self):
        for _ in range(int((GAP + 1) / DT)):
            self.extras.update(DT)
        self.assertIn(self.extras.kind, KINDS)

    def test_nobody_collects_before_the_first_hit(self):
        self.assertIsNone(self.collect("grow", None))
        self.assertEqual(self.extras.kind, "grow")

    def test_grow_wears_off(self):
        left = self.match.left
        self.assertEqual(self.collect("grow", left), "grow")
        self.assertGreater(left.height, PADDLE_HEIGHT)
        self.extras.update(LASTS)
        self.assertEqual(left.height, PADDLE_HEIGHT)

    def test_shrink_is_for_the_other_side(self):
        self.collect("shrink", self.match.left)
        self.assertEqual(self.match.left.height, PADDLE_HEIGHT)
        self.assertLess(self.match.right.height, PADDLE_HEIGHT)

    def test_a_long_paddle_stays_on_the_screen(self):
        left = self.match.left
        self.collect("grow", left)
        left.direction = 1
        for _ in range(300):
            left.move(DT)
        self.assertEqual(left.y + left.height / 2, HEIGHT / 2)

    def test_rocket_is_faster_but_has_a_limit(self):
        ball = self.match.ball
        before = ball.speed
        self.collect("rocket", self.match.left)
        self.assertGreater(ball.speed, before)
        for _ in range(9):
            self.collect("rocket", self.match.left)
        self.assertLessEqual(ball.speed, MAX_SPEED + 1e-6)

    def test_shield_saves_one_miss(self):
        match, ball = self.match, self.match.ball
        self.collect("shield", match.left)
        for expected in ("shield", "point"):
            ball.x, ball.y, ball.dx, ball.dy = -GOAL_X + 1, 200, -330, 0
            self.assertEqual(match.update(DT), expected)
        self.assertEqual(match.right_score, 1)

    def test_clear_puts_everything_back(self):
        self.collect("grow", self.match.left)
        self.collect("shield", self.match.left)
        self.extras.clear()
        self.assertEqual(self.match.left.height, PADDLE_HEIGHT)
        self.assertFalse(self.match.left.shield)

    def test_a_whole_match_collects_every_kind(self):
        rng = random.Random(4)
        match = Match(win_score=40, rng=rng)
        extras = Extras(match, rng)
        players = Computer(match.left, "medium", rng), Computer(match.right, "medium", rng)
        seen = set()
        for _ in range(60 * 60 * 90):
            for player in players:
                player.update(match.ball)
            match.update(DT)
            seen.add(extras.update(DT))
            if match.winner:
                break
        self.assertTrue(match.winner)
        self.assertEqual(seen - {None}, set(KINDS))


if __name__ == "__main__":
    unittest.main()
