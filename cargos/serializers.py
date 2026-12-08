from decimal import Decimal

from rest_framework import serializers

from .models import Cargo, TipoCargo


# Valida los datos para crear un cargo (solo formato; las reglas están en services.crear_cargo).
class CrearCargoSerializer(serializers.Serializer):
    id_usuario = serializers.IntegerField()
    # Solo acepta CUOTA_MENSUAL o EXTRAORDINARIO.
    tipo_cargo = serializers.ChoiceField(choices=TipoCargo.choices)
    concepto = serializers.CharField(max_length=150)
    # min_value evita montos de 0 o negativos antes de llegar a la BD.
    monto_total = serializers.DecimalField(max_digits=10, decimal_places=2,
                                           min_value=Decimal("0.01"))
    # El mes va de 1 a 12; es opcional (los cargos extraordinarios no lo necesitan).
    periodo_mes = serializers.IntegerField(min_value=1, max_value=12,
                                           required=False, allow_null=True)
    periodo_anio = serializers.IntegerField(required=False, allow_null=True)
    fecha_emision = serializers.DateField()
    fecha_vencimiento = serializers.DateField(required=False, allow_null=True)


# Forma en que se devuelve un cargo en las respuestas.
class CargoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cargo
        fields = ["id_cargo", "usuario", "tipo_cargo", "concepto",
                  "periodo_mes", "periodo_anio", "monto_total", "monto_pagado",
                  "saldo_pendiente", "estatus", "fecha_emision",
                  "fecha_vencimiento"]