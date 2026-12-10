from django.urls import path

from .views import MisPagosView

# Ruta del miembro: /api/mi/pagos/ (sus pagos). El prefijo lo pone config/urls.py.
urlpatterns = [
    path("", MisPagosView.as_view()),
]