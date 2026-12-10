from django.contrib.auth import authenticate, login, logout
from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from . import services
from .models import Rol, Usuario
from .serializers import (ActualizarUsuarioSerializer, CrearUsuarioSerializer,
                          LoginSerializer, UsuarioSerializer)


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

# GET /api/admin/usuarios/ lista socios; POST crea uno. Solo administradores.
class UsuarioListaCrearView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        # Filtros opcionales: ?rol=MIEMBRO  y  ?activo=true
        usuarios = Usuario.objects.all().order_by("id_usuario")
        rol = request.query_params.get("rol")
        activo = request.query_params.get("activo")
        if rol in Rol.values:
            usuarios = usuarios.filter(rol=rol)
        if activo in ("true", "false"):
            usuarios = usuarios.filter(activo=(activo == "true"))
        return Response(UsuarioSerializer(usuarios, many=True).data)

    def post(self, request):
        s = CrearUsuarioSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        # **s.validated_data pasa al servicio solo los campos ya validados.
        usuario = services.crear_usuario(admin=request.user, **s.validated_data)
        return Response(UsuarioSerializer(usuario).data, status=201)


# GET /api/admin/usuarios/<id>/ detalle; PATCH edita solo lo que se mande. Dar de baja = PATCH con activo false (no se borran usuarios para no perder su historial).
class UsuarioDetalleView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, id_usuario):
        usuario = get_object_or_404(Usuario, pk=id_usuario)
        return Response(UsuarioSerializer(usuario).data)

    def patch(self, request, id_usuario):
        usuario = get_object_or_404(Usuario, pk=id_usuario)
        s = ActualizarUsuarioSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        usuario = services.actualizar_usuario(
            admin=request.user, usuario=usuario, **s.validated_data)
        return Response(UsuarioSerializer(usuario).data)