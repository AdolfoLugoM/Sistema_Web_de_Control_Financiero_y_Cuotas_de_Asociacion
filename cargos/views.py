from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from usuarios.models import Usuario
from . import services
from .models import Cargo, EstatusCargo
from .serializers import CargoSerializer, CrearCargoSerializer


# GET /api/admin/cargos/ lista cargos; POST crea uno. Solo administradores.
class CargoListaCrearView(APIView):
    permission_classes = [IsAdmin]

    # Filtros opcionales por la URL: ?id_usuario=3 y ?estatus=PENDIENTE.
    def get(self, request):
        # Filtros opcionales: ?id_usuario=3  y  ?estatus=PENDIENTE
        cargos = Cargo.objects.all().order_by("-fecha_emision", "-id_cargo")
        id_usuario = request.query_params.get("id_usuario")
        estatus = request.query_params.get("estatus")
        # isdigit() evita errores si mandan texto en lugar de un número.
        if id_usuario and id_usuario.isdigit():
            cargos = cargos.filter(usuario_id=int(id_usuario))
        if estatus in EstatusCargo.values:
            cargos = cargos.filter(estatus=estatus)
        return Response(CargoSerializer(cargos, many=True).data)

    # Flujo: validar datos -> buscar al miembro (404 si no existe) -> llamar al servicio -> devolver el cargo.
    def post(self, request):
        s = CrearCargoSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        miembro = get_object_or_404(Usuario, pk=d["id_usuario"])
        cargo = services.crear_cargo(
            admin=request.user, miembro=miembro, tipo_cargo=d["tipo_cargo"],
            concepto=d["concepto"], monto_total=d["monto_total"],
            fecha_emision=d["fecha_emision"],
            fecha_vencimiento=d.get("fecha_vencimiento"),
            periodo_mes=d.get("periodo_mes"), periodo_anio=d.get("periodo_anio"),
        )
        return Response(CargoSerializer(cargo).data, status=201)