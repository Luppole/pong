import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from computer import Computer, landing_y
from game import HEIGHT, MAX_SPEED, PADDLE_HEIGHT, WALL_Y, Ball, Match

DT = 1 / 60


def playing(**kwargs):
    match = Match(rng=random.Random(1), **kwargs)
    match.wait = 0
    return match


class MatchTest(unittest.TestCase):
    def test_paddle_stays_on_the_screen(self):
        match = playing()
        match.left.direction = 1
        for _ in range(300):
            match.left.move(DT)
        self.assertEqual(match.left.y, HEIGHT / 2 - PADDLE_HEIGHT / 2)

    def test_ball_bounces_off_the_wall_once(self):
        match = playing()
        match.ball.x, match.ball.y = 0, WALL_Y - 1
        match.ball.dx, match.ball.dy = 10, 300
        self.assertEqual(match.update(DT), "wall")
        self.assertLess(match.ball.dy, 0)
        self.assertIsNone(match.update(DT))

    def test_paddle_returns_the_ball_faster(self):
        match = playing()
        match.ball.x, match.ball.y, match.ball.dx, match.ball.dy = 325, 0, 330, 0
        before = match.ball.speed
        self.assertEqual(match.update(DT), "paddle")
        self.assertLess(match.ball.dx, 0)
        self.assertGreater(match.ball.speed, before)
        self.assertEqual(match.rally, 1)

    def test_hitting_with_the_top_of_the_paddle_sends_the_ball_up(self):
        match = playing()
        match.ball.x, match.ball.y, match.ball.dx, match.ball.dy = 325, 40, 330, 0
        match.update(DT)
        self.assertGreater(match.ball.dy, 0)

    def test_a_very_fast_ball_does_not_go_through_the_paddle(self):
        match = playing()
        match.ball.x, match.ball.dx, match.ball.dy = 200, 20000, 0
        self.assertEqual(match.update(DT), "paddle")

    def test_speed_has_a_limit(self):
        match = playing()
        for _ in range(100):
            match._bounce(match.right)
        self.assertLessEqual(match.ball.speed, MAX_SPEED + 1e-6)

    def test_a_miss_scores_and_serves_to_the_player_who_missed(self):
        match = playing()
        match.ball.x, match.ball.y, match.ball.dx, match.ball.dy = 389, 200, 330, 0
        self.assertEqual(match.update(DT), "point")
        self.assertEqual((match.left_score, match.right_score), (1, 0))
        self.assertEqual(match.ball.x, 0)
        self.assertGreater(match.ball.dx, 0)

    def test_the_match_ends_at_the_winning_score(self):
        match = playing(win_score=2)
        match.right_score = 2
        self.assertEqual(match.winner, "right")
        x = match.ball.x
        match.update(DT)
        self.assertEqual(match.ball.x, x)


class ComputerTest(unittest.TestCase):
    def test_landing_point_counts_the_bounces(self):
        ball = Ball()
        ball.dx, ball.dy = 100, 200
        # 350 to the right is 700 up, which folds back from the top wall at 280.
        self.assertTrue(math.isclose(landing_y(ball, 350), -140))

    def test_harder_levels_win_against_easier_ones(self):
        rng = random.Random(3)
        match = Match(win_score=15, rng=rng)
        easy, hard = Computer(match.left, "easy", rng), Computer(match.right, "hard", rng)
        for _ in range(60 * 60 * 30):
            easy.update(match.ball)
            hard.update(match.ball)
            match.update(DT)
            if match.winner:
                break
        self.assertEqual(match.winner, "right")

    def test_the_hard_level_can_be_beaten(self):
        rng = random.Random(3)
        match = Match(win_score=7, rng=rng)
        players = Computer(match.left, "hard", rng), Computer(match.right, "hard", rng)
        for _ in range(60 * 60 * 30):
            for player in players:
                player.update(match.ball)
            match.update(DT)
        self.assertTrue(match.winner)


if __name__ == "__main__":
    unittest.main()
