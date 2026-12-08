from datetime import datetime
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from core.exceptions import ReglaNegocioError
from usuarios.models import Usuario
from .models import Egreso


# atomic: se guarda completo o no se guarda nada.
@transaction.atomic
def registrar_egreso(*, admin: Usuario, concepto: str, categoria: str,
                     monto: Decimal, fecha_egreso: datetime | None = None,
                     comprobante_ref: str | None = None) -> Egreso:
    # Solo un administrador puede registrar gastos.
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador registra egresos")
    # Si no se manda fecha, se usa la de ahora.
    return Egreso.objects.create(
        registrado_por=admin, concepto=concepto, categoria=categoria,
        monto=monto, fecha_egreso=fecha_egreso or timezone.now(),
        comprobante_ref=comprobante_ref,
    )