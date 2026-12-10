from django.urls import path

from .views import UsuarioDetalleView, UsuarioListaCrearView

urlpatterns = [
    path("", UsuarioListaCrearView.as_view()),
    path("<int:id_usuario>/", UsuarioDetalleView.as_view()),
]