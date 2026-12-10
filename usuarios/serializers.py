from decimal import Decimal

from rest_framework import serializers

from .models import Rol, Usuario


# Un serializer valida los datos que llegan a la API antes de usarlos.
class LoginSerializer(serializers.Serializer):
    # Debe ser un correo con formato válido; si no, la API responde 400.
    correo = serializers.EmailField()
    # write_only: se recibe, pero nunca se devuelve en una respuesta.
    password = serializers.CharField(write_only=True)

class CrearUsuarioSerializer(serializers.Serializer):
    correo = serializers.EmailField(max_length=100)
    password = serializers.CharField(write_only=True)
    nombre_completo = serializers.CharField(max_length=120)
    rol = serializers.ChoiceField(choices=Rol.choices, required=False)
    numero_socio = serializers.CharField(max_length=20, required=False,
                                         allow_null=True, allow_blank=True)
    cuota_mensual_base = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.00"), required=False)


class ActualizarUsuarioSerializer(serializers.Serializer):
    # Todos opcionales: solo se cambia lo que se manda (PATCH)
    correo = serializers.EmailField(max_length=100, required=False)
    nombre_completo = serializers.CharField(max_length=120, required=False)
    rol = serializers.ChoiceField(choices=Rol.choices, required=False)
    numero_socio = serializers.CharField(max_length=20, required=False,
                                         allow_null=True, allow_blank=True)
    cuota_mensual_base = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.00"), required=False)
    activo = serializers.BooleanField(required=False)


class UsuarioSerializer(serializers.ModelSerializer):
    # Nunca incluye la contraseña ni su hash
    class Meta:
        model = Usuario
        fields = ["id_usuario", "numero_socio", "nombre_completo", "correo",
                  "rol", "cuota_mensual_base", "activo", "fecha_registro"]