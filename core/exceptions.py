# Error propio para 'esto no se permite' (ej. abonar de más). La API lo convertirá en una respuesta 400 con el mensaje.
class ReglaNegocioError(Exception):
    """Se lanza cuando se rompe una regla del negocio."""