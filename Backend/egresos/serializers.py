from decimal import Decimal

from rest_framework import serializers

from .models import Egreso


# Valida los datos para registrar un egreso (gasto).
class CrearEgresoSerializer(serializers.Serializer):
    concepto = serializers.CharField(max_length=150)
    categoria = serializers.CharField(max_length=60)
    # El gasto debe ser mayor que 0.
    monto = serializers.DecimalField(max_digits=10, decimal_places=2,
                                     min_value=Decimal("0.01"))
    # Opcional: si no se manda, el servicio usa la fecha de ahora.
    fecha_egreso = serializers.DateTimeField(required=False)
    comprobante_ref = serializers.CharField(max_length=100, required=False,
                                            allow_null=True)


# Forma en que se devuelve un egreso.
class EgresoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Egreso
        fields = ["id_egreso", "registrado_por", "concepto", "categoria",
                  "monto", "fecha_egreso", "comprobante_ref"]