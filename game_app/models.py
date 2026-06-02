from django.conf import settings
from django.db import models


class GameResult(models.Model):
    """A single completed game, used to power stats and the leaderboard."""

    DIFFICULTY_CHOICES = [
        ("easy", "Easy (4x4)"),
        ("medium", "Medium (6x6)"),
        ("hard", "Hard (8x8)"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="game_results",
    )
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES)
    moves = models.PositiveIntegerField()
    time_seconds = models.PositiveIntegerField(help_text="Completion time in seconds")
    score = models.PositiveIntegerField()
    completed = models.BooleanField(default=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-score", "time_seconds"]
        indexes = [
            models.Index(fields=["-score"]),
            models.Index(fields=["user", "-completed_at"]),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.difficulty} - {self.score} pts"

    # ------------------------------------------------------------------
    # Server-side scoring (never trust the client with the final number)
    # ------------------------------------------------------------------
    GRID_PAIRS = {"easy": 8, "medium": 18, "hard": 32}
    BASE_POINTS = {"easy": 1000, "medium": 2500, "hard": 5000}

    @classmethod
    def calculate_score(cls, difficulty, moves, time_seconds):
        """
        Score rewards speed, fewer moves, and accuracy.

          base            -> difficulty constant
          move penalty    -> extra moves beyond the minimum cost points
          time penalty    -> each second costs points
          accuracy bonus  -> perfect play (minimum moves) gets a multiplier
        """
        pairs = cls.GRID_PAIRS.get(difficulty, 8)
        base = cls.BASE_POINTS.get(difficulty, 1000)
        min_moves = pairs  # one successful "move" (two flips) per pair, ideally

        moves = max(int(moves), min_moves)
        time_seconds = max(int(time_seconds), 1)

        move_penalty = (moves - min_moves) * 15
        time_penalty = time_seconds * 5

        accuracy = min_moves / moves  # 1.0 == perfect
        accuracy_bonus = int(base * 0.5 * accuracy)

        score = base + accuracy_bonus - move_penalty - time_penalty
        return max(score, 10)
