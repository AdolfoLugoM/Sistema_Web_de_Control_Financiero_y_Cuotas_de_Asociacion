from rest_framework import serializers


# Un serializer valida los datos que llegan a la API antes de usarlos.
class LoginSerializer(serializers.Serializer):
    # Debe ser un correo con formato válido; si no, la API responde 400.
    correo = serializers.EmailField()
    # write_only: se recibe, pero nunca se devuelve en una respuesta.
    password = serializers.CharField(write_only=True)