from decimal import Decimal

from rest_framework import serializers

from .models import Cargo, TipoCargo


# Valida los datos para crear un cargo (solo formato; las reglas están en services.crear_cargo).
class CrearCargoSerializer(serializers.Serializer):
    # Opcional: no se manda cuando el cargo es para todo el padrón.
    id_usuario = serializers.IntegerField(required=False, allow_null=True)
    # true = cargo extraordinario para todos los miembros activos.
    todo_el_padron = serializers.BooleanField(default=False)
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
        # validate() revisa los campos juntos, no uno por uno.
    def validate(self, datos):
        if datos["todo_el_padron"]:
            # El documento solo permite asignar a todo el padrón los cargos extraordinarios.
            if datos["tipo_cargo"] != TipoCargo.EXTRAORDINARIO:
                raise serializers.ValidationError(
                    "Solo los cargos extraordinarios se asignan a todo el padrón")
            if datos.get("id_usuario"):
                raise serializers.ValidationError(
                    "No mandes id_usuario si el cargo es para todo el padrón")
        elif not datos.get("id_usuario"):
            raise serializers.ValidationError({"id_usuario": "Elige un miembro"})
        return datos


# Forma en que se devuelve un cargo en las respuestas.
class CargoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cargo
        fields = ["id_cargo", "usuario", "tipo_cargo", "concepto",
                  "periodo_mes", "periodo_anio", "monto_total", "monto_pagado",
                  "saldo_pendiente", "estatus", "fecha_emision",
                  "fecha_vencimiento"]