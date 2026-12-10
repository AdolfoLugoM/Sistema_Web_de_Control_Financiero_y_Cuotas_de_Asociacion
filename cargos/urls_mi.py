from django.urls import path

from .views import MiCargoDetalleView, MiResumenView, MisCargosView

urlpatterns = [
    path("", MisCargosView.as_view()),
    path("resumen/", MiResumenView.as_view()),
    path("<int:id_cargo>/", MiCargoDetalleView.as_view()),
]