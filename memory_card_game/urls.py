from django.contrib import admin
from django.urls import path, include

admin.site.site_header = "Memory Card Game Admin"
admin.site.site_title = "Memory Card Game Admin"
admin.site.index_title = "Dashboard"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("users.urls")),
    path("", include("game_app.urls")),
]
