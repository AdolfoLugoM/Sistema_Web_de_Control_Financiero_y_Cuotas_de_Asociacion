from django.urls import path

from .views import EgresoListaCrearView

# '' = /api/admin/egresos/ (el prefijo lo pone config/urls.py).
urlpatterns = [
    path("", EgresoListaCrearView.as_view()),
]