from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from usuarios.models import Usuario
from . import services
from .models import Pago
from .serializers import (CancelarPagoSerializer, PagoSerializer,
                          RegistrarPagoSerializer)


# POST /api/admin/pagos/ : registra un pago.
class PagoCrearView(APIView):
    permission_classes = [IsAdmin]   # solo administradores

    # Flujo: validar datos -> buscar al miembro -> llamar al servicio -> devolver el recibo.
    def post(self, request):
        s = RegistrarPagoSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        # get_object_or_404: si el usuario no existe, responde 404.
        miembro = get_object_or_404(Usuario, pk=d["id_usuario"])
        # Toda la lógica de dinero está en el servicio; la vista no calcula nada.
        pago = services.registrar_pago(
            admin=request.user,
            miembro=miembro,
            metodo_pago=d["metodo_pago"],
            aplicaciones=[services.Aplicacion(a["id_cargo"], a["monto"])
                          for a in d["aplicaciones"]],
            referencia=d.get("referencia"),
            fecha_pago=d.get("fecha_pago"),
        )
        # 201 = creado.
        return Response(PagoSerializer(pago).data, status=201)


# POST /api/admin/pagos/<id>/cancelar/ : cancela un pago (no lo borra).
class PagoCancelarView(APIView):
    permission_classes = [IsAdmin]

    # Valida el motivo, confirma que el pago exista (404) y llama al servicio de cancelación.
    def post(self, request, id_pago):
        s = CancelarPagoSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        get_object_or_404(Pago, pk=id_pago)   # 404 si no existe
        pago = services.cancelar_pago(
            admin=request.user, pago_id=id_pago, motivo=s.validated_data["motivo"])
        return Response(PagoSerializer(pago).data)