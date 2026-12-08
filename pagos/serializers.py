from rest_framework import serializers

from .models import DetallePago, MetodoPago, Pago


# Una parte del pago: cuánto se abona a cuál cargo.
class AplicacionSerializer(serializers.Serializer):
    id_cargo = serializers.IntegerField()
    monto = serializers.DecimalField(max_digits=10, decimal_places=2)


# Valida lo que manda el cliente al registrar un pago. Solo valida formato; las reglas de dinero las revisa services.registrar_pago.
class RegistrarPagoSerializer(serializers.Serializer):
    id_usuario = serializers.IntegerField()
    # ChoiceField: solo acepta EFECTIVO, TRANSFERENCIA o TARJETA.
    metodo_pago = serializers.ChoiceField(choices=MetodoPago.choices)
    referencia = serializers.CharField(max_length=80, required=False, allow_null=True)
    fecha_pago = serializers.DateTimeField(required=False)
    # many=True: una lista de abonos (un pago puede abonar a varios cargos).
    aplicaciones = AplicacionSerializer(many=True)


# Para cancelar solo se necesita el motivo.
class CancelarPagoSerializer(serializers.Serializer):
    motivo = serializers.CharField(max_length=150)


# ModelSerializer arma los campos solo a partir del modelo.
class DetallePagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DetallePago
        fields = ["id_detalle", "cargo", "monto_abonado"]


# Forma en que se devuelve un pago (el recibo con sus abonos).
class PagoSerializer(serializers.ModelSerializer):
    # read_only: solo se muestra en la respuesta; usa el related_name 'detalles' del modelo.
    detalles = DetallePagoSerializer(many=True, read_only=True)

    class Meta:
        model = Pago
        fields = ["id_pago", "usuario", "registrado_por", "fecha_pago",
                  "monto_total_recibido", "metodo_pago", "referencia",
                  "cancelado", "motivo_cancelacion", "cancelado_por",
                  "fecha_cancelacion", "detalles"]