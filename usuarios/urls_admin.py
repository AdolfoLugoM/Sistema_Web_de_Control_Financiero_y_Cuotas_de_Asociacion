from django.urls import path

from .views import UsuarioDetalleView, UsuarioListaCrearView

# Rutas del administrador para usuarios: /api/admin/usuarios/ y /api/admin/usuarios/<id>/ (el prefijo lo pone config/urls.py). Este archivo es distinto de urls.py, que es el del login.
urlpatterns = [
    path("", UsuarioListaCrearView.as_view()),
    path("<int:id_usuario>/", UsuarioDetalleView.as_view()),
]