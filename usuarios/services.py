from decimal import Decimal

from django.db import transaction

from core.exceptions import ReglaNegocioError
from .models import Rol, Usuario


@transaction.atomic
def crear_usuario(*, admin: Usuario, correo: str, password: str,
                  nombre_completo: str, rol: str = Rol.MIEMBRO,
                  numero_socio: str | None = None,
                  cuota_mensual_base: Decimal = Decimal("0.00")) -> Usuario:
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador crea usuarios")
    correo = correo.strip().lower()
    numero_socio = numero_socio or None   # texto vacío se guarda como "sin número"
    if Usuario.objects.filter(correo=correo).exists():
        raise ReglaNegocioError("Ya existe un usuario con ese correo")
    if numero_socio and Usuario.objects.filter(numero_socio=numero_socio).exists():
        raise ReglaNegocioError("Ya existe un socio con ese número")
    # create_user guarda la contraseña con hash (bcrypt), nunca en texto
    return Usuario.objects.create_user(
        correo=correo, password=password, nombre_completo=nombre_completo,
        rol=rol, numero_socio=numero_socio, cuota_mensual_base=cuota_mensual_base,
    )


@transaction.atomic
def actualizar_usuario(*, admin: Usuario, usuario: Usuario, **cambios) -> Usuario:
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador edita usuarios")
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