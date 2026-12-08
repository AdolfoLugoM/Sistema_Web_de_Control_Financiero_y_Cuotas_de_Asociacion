from django.urls import path

from .views import CargoListaCrearView

# '' = /api/admin/cargos/ (el prefijo lo pone config/urls.py).
urlpatterns = [
    path("", CargoListaCrearView.as_view()),
]