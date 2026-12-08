from django.urls import path

from .views import CargoListaCrearView

urlpatterns = [
    path("", CargoListaCrearView.as_view()),
]