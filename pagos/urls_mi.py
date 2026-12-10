from django.urls import path

from .views import MisPagosView

urlpatterns = [
    path("", MisPagosView.as_view()),
]