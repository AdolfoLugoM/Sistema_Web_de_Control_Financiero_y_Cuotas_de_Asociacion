from decimal import Decimal

from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from core.dinero import decimales_a_texto
from core.permissions import IsAdmin, IsMiembro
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
                # Todo el padrón: un cargo por cada miembro activo; responde con la lista.
        if d["todo_el_padron"]:
            cargos = services.crear_cargo_padron(
                admin=request.user, tipo_cargo=d["tipo_cargo"],
                concepto=d["concepto"],
                monto_total=d["monto_total"], fecha_emision=d["fecha_emision"],
                fecha_vencimiento=d.get("fecha_vencimiento"),
                periodo_mes=d.get("periodo_mes"), periodo_anio=d.get("periodo_anio"),
            )
            return Response(CargoSerializer(cargos, many=True).data, status=201)
        miembro = get_object_or_404(Usuario, pk=d["id_usuario"])
        cargo = services.crear_cargo(
            admin=request.user, miembro=miembro, tipo_cargo=d["tipo_cargo"],
            concepto=d["concepto"], monto_total=d["monto_total"],
            fecha_emision=d["fecha_emision"],
            fecha_vencimiento=d.get("fecha_vencimiento"),
            periodo_mes=d.get("periodo_mes"), periodo_anio=d.get("periodo_anio"),
        )
        return Response(CargoSerializer(cargo).data, status=201)

# GET /api/mi/cargos/ : solo los cargos de quien inició sesión.
class MisCargosView(APIView):
    permission_classes = [IsMiembro]   # solo miembros, solo lectura

    def get(self, request):
        # filter(usuario=request.user): nunca se recibe un id desde afuera
        cargos = Cargo.objects.filter(usuario=request.user).order_by(
            "-fecha_emision", "-id_cargo")
        estatus = request.query_params.get("estatus")
        if estatus in EstatusCargo.values:
            cargos = cargos.filter(estatus=estatus)
        return Response(CargoSerializer(cargos, many=True).data)


# GET /api/mi/cargos/<id>/ : detalle de uno de MIS cargos.
class MiCargoDetalleView(APIView):
    permission_classes = [IsMiembro]

    def get(self, request, id_cargo):
        # Protección contra IDOR (referencia directa insegura a objetos: ver datos de otro cambiando el id en la URL).
        # Si el cargo es de otro socio, responde 404 (no se revela que existe)
        cargo = get_object_or_404(Cargo, pk=id_cargo, usuario=request.user)
        return Response(CargoSerializer(cargo).data)


# GET /api/mi/cargos/resumen/ : cuánto debo en total.
class MiResumenView(APIView):
    permission_classes = [IsMiembro]

    def get(self, request):
        # aggregate(Sum) suma todos los saldos; Coalesce devuelve 0.00 si el socio no tiene cargos.
        cargos = Cargo.objects.filter(usuario=request.user)
        total = cargos.aggregate(
            t=Coalesce(Sum("saldo_pendiente"), Decimal("0.00")))["t"]
        abiertos = cargos.exclude(estatus=EstatusCargo.LIQUIDADO).count()
        return Response(decimales_a_texto(
            {"saldo_pendiente_total": total, "cargos_abiertos": abiertos}))