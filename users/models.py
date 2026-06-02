from django.contrib.auth.models import AbstractUser
from django.db import models


class UserProfile(AbstractUser):
    """
    Custom user model.

    Extends Django's AbstractUser so we keep secure password hashing,
    session management and the admin integration for free, while adding the
    game-specific fields required by the spec. Stored in the `user_profiles`
    table.

    AbstractUser already provides: username, email, password, is_staff,
    is_active, date_joined, etc.
    """

    full_name = models.CharField(max_length=150, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)

    # Game statistics
    highest_score = models.PositiveIntegerField(default=0)
    total_games_played = models.PositiveIntegerField(default=0)
    wins = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    # Make email unique and required at the database level.
    email = models.EmailField(unique=True)

    REQUIRED_FIELDS = ["email", "full_name"]

    class Meta:
        db_table = "user_profiles"
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.username} ({self.full_name})" if self.full_name else self.username

    @property
    def win_rate(self):
        if not self.total_games_played:
            return 0
        return round((self.wins / self.total_games_played) * 100, 1)
