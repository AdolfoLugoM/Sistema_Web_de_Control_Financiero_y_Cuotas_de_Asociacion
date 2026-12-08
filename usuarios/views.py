from django.contrib.auth import authenticate, login, logout
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import LoginSerializer


# Vista de login: POST /api/auth/login/ . Las vistas solo reciben y validan; las reglas viven en services.
class LoginView(APIView):
    permission_classes = [AllowAny]   # aquí aún no hay sesión

    # Valida el JSON con el serializer; si falta algo o está mal, DRF responde 400 solo.
    def post(self, request):
        s = LoginSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        # authenticate revisa correo y contraseña (compara con el hash bcrypt).
        usuario = authenticate(
            request,
            username=s.validated_data["correo"].lower(),
            password=s.validated_data["password"],
        )
        # authenticate también rechaza a los usuarios con activo=False
        if usuario is None:
            return Response({"detail": "Correo o contraseña incorrectos"}, status=401)
        # Crea la sesión: el navegador recibe una cookie y las siguientes peticiones ya van autenticadas.
        login(request, usuario)
        return Response({"id_usuario": usuario.id_usuario,
                         "nombre_completo": usuario.nombre_completo,
                         "rol": usuario.rol})


# Cierra la sesión: POST /api/auth/logout/ .
class LogoutView(APIView):
    # logout borra la sesión del servidor. 204 = listo, sin contenido.
    def post(self, request):   # exige sesión por el permiso por defecto
        logout(request)
        return Response(status=204)