from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from cargos.models import Cargo
from core.dinero import calcular_estatus
from core.exceptions import ReglaNegocioError
from usuarios.models import Usuario
from .models import DetallePago, Pago

CERO = Decimal("0.00")


@dataclass(frozen=True)
# Una instrucción: 'abonar monto al cargo id_cargo'. frozen=True: no se puede modificar después.
class Aplicacion:
    id_cargo: int
    monto: Decimal


# atomic: todo lo de la función es UNA sola operación; si algo falla a la mitad se deshace todo (rollback). Es la A de ACID (Atomicidad, Consistencia, Aislamiento y Durabilidad: las garantías de una transacción; la A significa que se hace todo o no se hace nada).
@transaction.atomic
def registrar_pago(*, admin: Usuario, miembro: Usuario, metodo_pago: str,
                   aplicaciones: list[Aplicacion], referencia: str | None = None,
                   fecha_pago: datetime | None = None) -> Pago:
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador registra pagos")
    if not aplicaciones:
        raise ReglaNegocioError("El pago debe abonar al menos a un cargo")

    # Evita que el mismo cargo aparezca dos veces en un pago.
    ids = [a.id_cargo for a in aplicaciones]
    if len(ids) != len(set(ids)):
        raise ReglaNegocioError("Un cargo aparece dos veces en el mismo pago")

    # Bloquea las filas de los cargos (evita que dos pagos choquen).
    # El filtro por miembro impide abonar a cargos ajenos (IDOR: referencia directa insegura a objetos, es decir, acceder a datos de otro usuario solo cambiando un id).
    # select_for_update bloquea estas filas mientras dura la transacción, así dos pagos simultáneos al mismo cargo no se pisan.
    cargos = {
        c.pk: c
        for c in Cargo.objects.select_for_update()
        .filter(pk__in=ids, usuario=miembro).order_by("pk")
    }
    if len(cargos) != len(ids):
        raise ReglaNegocioError("Algún cargo no existe o no pertenece al miembro")

    # Valida cada abono: mayor que 0 y no mayor que el saldo pendiente.
    for a in aplicaciones:
        if a.monto <= 0:
            raise ReglaNegocioError("Cada abono debe ser mayor que cero")
        if a.monto > cargos[a.id_cargo].saldo_pendiente:
            raise ReglaNegocioError(
                f"El abono excede el saldo del cargo {a.id_cargo}")

    # Crea el recibo (Pago) con el total recibido.
    pago = Pago.objects.create(
        usuario=miembro, registrado_por=admin, metodo_pago=metodo_pago,
        referencia=referencia, fecha_pago=fecha_pago or timezone.now(),
        monto_total_recibido=sum((a.monto for a in aplicaciones), CERO),
    )
    # Crea todos los abonos en una sola consulta.
    DetallePago.objects.bulk_create(
        [DetallePago(pago=pago, cargo_id=a.id_cargo, monto_abonado=a.monto)
         for a in aplicaciones]
    )

    for a in aplicaciones:
        c = cargos[a.id_cargo]
        c.monto_pagado += a.monto
        c.saldo_pendiente = c.monto_total - c.monto_pagado
        c.estatus = calcular_estatus(c.monto_total, c.monto_pagado)
        c.save(update_fields=["monto_pagado", "saldo_pendiente", "estatus"])

    return pago

@transaction.atomic
def cancelar_pago(*, admin: Usuario, pago_id: int, motivo: str) -> Pago:
    """Cancela un recibo: regresa el saldo a los cargos y conserva el historial."""
    if not admin.es_admin:
        raise ReglaNegocioError("Solo un administrador cancela pagos")
    if not motivo.strip():
        raise ReglaNegocioError("El motivo de la cancelación es obligatorio")
    # Bloquea el pago para que nadie lo cancele dos veces al mismo tiempo.
    pago = Pago.objects.select_for_update().get(pk=pago_id)
    if pago.cancelado:
        raise ReglaNegocioError("El pago ya está cancelado")

    # Trae los abonos del pago junto con su cargo (select_related evita consultas de más).
    detalles = list(DetallePago.objects.filter(pago=pago)
                    .select_related("cargo").order_by("cargo_id"))
    cargos = {c.pk: c for c in Cargo.objects.select_for_update()
              .filter(pk__in=[d.cargo.pk for d in detalles]).order_by("pk")}
    for d in detalles:
        c = cargos[d.cargo.pk]
        c.monto_pagado -= d.monto_abonado
        c.saldo_pendiente = c.monto_total - c.monto_pagado
        c.estatus = calcular_estatus(c.monto_total, c.monto_pagado)
        c.save(update_fields=["monto_pagado", "saldo_pendiente", "estatus"])

    # Único cambio permitido sobre un pago: las columnas de cancelación
    Pago.objects.filter(pk=pago.pk).update(
        cancelado=True, motivo_cancelacion=motivo, cancelado_por=admin,
        fecha_cancelacion=timezone.now())
    pago.refresh_from_db()
    return pago