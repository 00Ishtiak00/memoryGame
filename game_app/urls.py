from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("play/", views.play, name="play"),
    path("submit-result/", views.submit_result, name="submit_result"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
]
