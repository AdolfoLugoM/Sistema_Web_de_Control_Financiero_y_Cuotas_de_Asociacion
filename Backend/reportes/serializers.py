from rest_framework import serializers


# Valida las fechas del corte de caja; DateField acepta el formato AAAA-MM-DD.
class RangoFechasSerializer(serializers.Serializer):
    desde = serializers.DateField()
    hasta = serializers.DateField()