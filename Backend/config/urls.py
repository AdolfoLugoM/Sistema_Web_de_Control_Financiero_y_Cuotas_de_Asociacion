"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    # Cada app expone sus rutas con include(); aquí se les da su prefijo.
    path("api/auth/", include("usuarios.urls")),
    # Rutas del administrador para pagos (la vista exige IsAdmin).
    path("api/admin/pagos/", include("pagos.urls")),
    # Cargos del administrador.
    path("api/admin/cargos/", include("cargos.urls")),
    # Egresos (gastos) del administrador.
    path("api/admin/egresos/", include("egresos.urls")),
    # Corte de caja y fondo disponible.
    path("api/admin/reportes/", include("reportes.urls")),
    # Rutas del miembro (solo lectura, solo sus propios datos).
    path("api/mi/cargos/", include("cargos.urls_mi")),
    path("api/mi/pagos/", include("pagos.urls_mi")),
    # Alta, consulta y baja de usuarios por el administrador.
    path("api/admin/usuarios/", include("usuarios.urls_admin")),
    # Página de login. ensure_csrf_cookie hace que el navegador reciba la cookie "csrftoken".
    # CSRF = ataque que usa tu sesión abierta para mandar peticiones falsas;
    # nuestro JavaScript manda esa cookie en un encabezado para demostrar que la petición es legítima.
    path("", ensure_csrf_cookie(TemplateView.as_view(template_name="index.html"))),
    # Páginas del frontend: panel del administrador y página del miembro
    path("panel/", ensure_csrf_cookie(TemplateView.as_view(template_name="panel.html"))),
    path("mi/", ensure_csrf_cookie(TemplateView.as_view(template_name="mi.html"))),
]
