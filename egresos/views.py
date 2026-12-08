from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from . import services
from .models import Egreso
from .serializers import CrearEgresoSerializer, EgresoSerializer


# GET /api/admin/egresos/ lista los gastos; POST registra uno. Solo administradores.
class EgresoListaCrearView(APIView):
    permission_classes = [IsAdmin]

    # Los más recientes primero.
    def get(self, request):
        egresos = Egreso.objects.all().order_by("-fecha_egreso", "-id_egreso")
        return Response(EgresoSerializer(egresos, many=True).data)

    # Valida, y el servicio registrar_egreso hace el trabajo.
    def post(self, request):
        s = CrearEgresoSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        egreso = services.registrar_egreso(
            admin=request.user, concepto=d["concepto"], categoria=d["categoria"],
            monto=d["monto"], fecha_egreso=d.get("fecha_egreso"),
            comprobante_ref=d.get("comprobante_ref"),
        )
        return Response(EgresoSerializer(egreso).data, status=201)