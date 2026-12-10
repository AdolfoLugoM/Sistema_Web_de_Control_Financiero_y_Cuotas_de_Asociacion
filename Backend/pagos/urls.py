from django.urls import path

from .views import PagoCancelarView, PagoCrearView

# '' = POST /api/admin/pagos/ ; '<int:id_pago>/cancelar/' captura el id del pago de la URL y lo pasa a la vista.
urlpatterns = [
    path("", PagoCrearView.as_view()),
    path("<int:id_pago>/cancelar/", PagoCancelarView.as_view()),
]