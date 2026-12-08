from datetime import date
from decimal import Decimal

from django.db import transaction

from core.exceptions import ReglaNegocioError
from usuarios.models import Usuario
from .models import Cargo, EstatusCargo


# atomic: el cargo se crea completo o no se crea.
@transaction.atomic
def crear_cargo(*, admin: Usuario, miembro: Usuario, tipo_cargo: str,
                concepto: str, monto_total: Decimal, fecha_emision: date,
                fecha_vencimiento: date | None = None,
                periodo_mes: int | None = None,
                periodo_anio: int | None = None) -> Cargo:
    # Solo un administrador crea cargos.
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador crea cargos")
    if monto_total <= 0:
        raise ReglaNegocioError("El monto del cargo debe ser mayor que cero")
    # El vencimiento no puede ser anterior a la emisión.
    if fecha_vencimiento and fecha_vencimiento < fecha_emision:
        raise ReglaNegocioError("El vencimiento no puede ser anterior a la emisión")
    # Un cargo nuevo nace sin pagos: saldo = total y estatus PENDIENTE
    # Un cargo nuevo nace sin pagos: monto_pagado = 0, saldo = total y estatus PENDIENTE.
    return Cargo.objects.create(
        usuario=miembro, tipo_cargo=tipo_cargo, concepto=concepto,
        periodo_mes=periodo_mes, periodo_anio=periodo_anio,
        monto_total=monto_total, monto_pagado=Decimal("0.00"),
        saldo_pendiente=monto_total, estatus=EstatusCargo.PENDIENTE,
        fecha_emision=fecha_emision, fecha_vencimiento=fecha_vencimiento,
    )