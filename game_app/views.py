import json

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Max, Min
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from users.models import UserProfile
from .models import GameResult


def home(request):
    top_players = UserProfile.objects.filter(total_games_played__gt=0).order_by("-highest_score")[:5]
    return render(request, "home.html", {"top_players": top_players})


@login_required
def play(request):
    return render(request, "game/play.html")


@login_required
@require_POST
def submit_result(request):
    """
    Receive a completed game from the front-end via AJAX, recompute the score
    on the server, persist it, and update the player's lifetime stats.
    """
    try:
        data = json.loads(request.body)
        difficulty = data.get("difficulty")
        moves = int(data.get("moves", 0))
        time_seconds = int(data.get("time_seconds", 0))
        won = bool(data.get("won", False))
    except (ValueError, TypeError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid payload."}, status=400)

    if difficulty not in dict(GameResult.DIFFICULTY_CHOICES):
        return JsonResponse({"error": "Invalid difficulty."}, status=400)

    score = GameResult.calculate_score(difficulty, moves, time_seconds) if won else 0

    GameResult.objects.create(
        user=request.user,
        difficulty=difficulty,
        moves=moves,
        time_seconds=time_seconds,
        score=score,
        completed=won,
    )

    # Update lifetime stats on the user profile.
    user = request.user
    user.total_games_played += 1
    if won:
        user.wins += 1
        if score > user.highest_score:
            user.highest_score = score
    user.save(update_fields=["total_games_played", "wins", "highest_score"])

    return JsonResponse(
        {
            "score": score,
            "highest_score": user.highest_score,
            "total_games_played": user.total_games_played,
            "wins": user.wins,
            "new_best": won and score >= user.highest_score,
        }
    )


def leaderboard(request):
    """Top players ranked by highest score, with fastest-time tie-break info."""
    players = (
        UserProfile.objects.filter(total_games_played__gt=0)
        .order_by("-highest_score", "username")[:50]
    )

    fastest = (
        GameResult.objects.filter(completed=True)
        .values("user__username", "user__full_name")
        .annotate(best_time=Min("time_seconds"), games=Count("id"))
        .order_by("best_time")[:10]
    )

    return render(
        request,
        "game/leaderboard.html",
        {"players": players, "fastest": fastest},
    )
