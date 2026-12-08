from django.urls import path
from .views import LoginView, LogoutView

# Rutas de la app usuarios; se montan bajo /api/auth/ desde config/urls.py.
urlpatterns = [
    path("login/", LoginView.as_view()),
    path("logout/", LogoutView.as_view()),
]