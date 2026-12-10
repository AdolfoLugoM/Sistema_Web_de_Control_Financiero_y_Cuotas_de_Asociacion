from django.urls import path

from .views import MiCargoDetalleView, MiResumenView, MisCargosView

# Rutas del miembro: /api/mi/cargos/ (lista), /api/mi/cargos/resumen/ (total que debe)
# y /api/mi/cargos/<id>/ (detalle de uno propio). El prefijo lo pone config/urls.py.
urlpatterns = [
    path("", MisCargosView.as_view()),
    path("resumen/", MiResumenView.as_view()),
    path("<int:id_cargo>/", MiCargoDetalleView.as_view()),
]