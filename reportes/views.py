from rest_framework.response import Response
from rest_framework.views import APIView

from core.dinero import decimales_a_texto
from core.permissions import IsAdmin
from .selectors import calcular_corte_caja, fondo_disponible
from .serializers import RangoFechasSerializer


# GET /api/admin/reportes/corte-caja/ : corte de caja entre dos fechas. Solo lectura, solo administradores.
class CorteCajaView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        # Ejemplo: /api/admin/reportes/corte-caja/?desde=2026-12-01&hasta=2026-12-31
        # Las fechas llegan por la URL (query_params), no en un JSON (formato de texto para enviar datos).
        s = RangoFechasSerializer(data=request.query_params)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        # Toda la cuenta la hace el selector; la vista solo entrega el resultado.
        return Response(decimales_a_texto(calcular_corte_caja(d["desde"], d["hasta"])))


# GET /api/admin/reportes/fondo/ : lo recaudado, lo gastado y el saldo disponible.
class FondoView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        return Response(decimales_a_texto(fondo_disponible()))
    