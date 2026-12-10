from decimal import Decimal

from django.db import transaction

from core.exceptions import ReglaNegocioError
from .models import Rol, Usuario


# atomic: se guarda completo o no se guarda nada (todo o nada).
@transaction.atomic
def crear_usuario(*, admin: Usuario, correo: str, password: str,
                  nombre_completo: str, rol: str = Rol.MIEMBRO,
                  numero_socio: str | None = None,
                  cuota_mensual_base: Decimal = Decimal("0.00")) -> Usuario:
    # Solo un administrador puede crear usuarios.
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador crea usuarios")
    # Se limpia el correo (espacios y mayúsculas) para que no haya duplicados disfrazados.
    correo = correo.strip().lower()
    numero_socio = numero_socio or None   # texto vacío se guarda como "sin número"
    # Se revisa antes de guardar para dar un mensaje claro en lugar de un error de la base de datos.
    if Usuario.objects.filter(correo=correo).exists():
        raise ReglaNegocioError("Ya existe un usuario con ese correo")
    if numero_socio and Usuario.objects.filter(numero_socio=numero_socio).exists():
        raise ReglaNegocioError("Ya existe un socio con ese número")
    # create_user guarda la contraseña con hash (bcrypt), nunca en texto.
    return Usuario.objects.create_user(
        correo=correo, password=password, nombre_completo=nombre_completo,
        rol=rol, numero_socio=numero_socio, cuota_mensual_base=cuota_mensual_base,
    )


@transaction.atomic
# Edita solo los campos que lleguen (PATCH = actualización parcial); no se puede cambiar la contraseña aquí.
def actualizar_usuario(*, admin: Usuario, usuario: Usuario, **cambios) -> Usuario:
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador edita usuarios")
    # Al revisar duplicados se excluye al propio usuario (exclude(pk=...)) para poder guardarlo sin cambiar su correo.
    if "correo" in cambios:
        cambios["correo"] = cambios["correo"].strip().lower()
        if Usuario.objects.filter(correo=cambios["correo"]).exclude(pk=usuario.pk).exists():
            raise ReglaNegocioError("Ya existe un usuario con ese correo")
    if "numero_socio" in cambios:
        cambios["numero_socio"] = cambios["numero_socio"] or None
        numero = cambios["numero_socio"]
        if numero and Usuario.objects.filter(numero_socio=numero).exclude(pk=usuario.pk).exists():
            raise ReglaNegocioError("Ya existe un socio con ese número")
    for campo, valor in cambios.items():
        setattr(usuario, campo, valor)
    usuario.save(update_fields=list(cambios))   # solo guarda lo que cambió
    return usuario