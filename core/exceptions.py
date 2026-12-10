from rest_framework.response import Response
from rest_framework.views import exception_handler

# Error propio para 'esto no se permite' (ej. abonar de más). La API (la interfaz con la que el frontend habla con el servidor) lo convertirá en una respuesta 400 con el mensaje.
class ReglaNegocioError(Exception):
    """Se lanza cuando se rompe una regla del negocio."""

# Manejador global de errores de DRF: si el servicio lanza ReglaNegocioError, responde 400 con el mensaje; el resto de errores los maneja DRF normal.
def manejador_errores(exc, context):
    if isinstance(exc, ReglaNegocioError):
        return Response({"detail": str(exc)}, status=400)
    return exception_handler(exc, context)