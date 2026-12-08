from django.urls import path

from .views import CorteCajaView, FondoView

# /api/admin/reportes/corte-caja/ y /api/admin/reportes/fondo/ (el prefijo lo pone config/urls.py).
urlpatterns = [
    path("corte-caja/", CorteCajaView.as_view()),
    path("fondo/", FondoView.as_view()),
]