from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from usuarios.models import Usuario
from cargos.models import Cargo

# Formas de pago permitidas.
class MetodoPago(models.TextChoices):
    EFECTIVO = "EFECTIVO", "Efectivo"
    TRANSFERENCIA = "TRANSFERENCIA", "Transferencia"
    TARJETA = "TARJETA", "Tarjeta"


# Base que vuelve los registros INMUTABLES: se pueden crear, pero no editar ni borrar (auditoría).
class Inmutable(models.Model):
    """Permite crear, pero nunca editar ni borrar."""

    class Meta:
        # abstract: no crea tabla; solo sirve de molde para otras clases.
        abstract = True

    # _state.adding es True solo al crear; si es False el registro ya existe y sería una edición.
    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError(f"{self.__class__.__name__} es inmutable")
        super().save(*args, **kwargs)

    # Borrar siempre está prohibido.
    def delete(self, *args, **kwargs):
        raise ValidationError(f"{self.__class__.__name__} es inmutable")


# Pago = el recibo completo (una entrega de dinero).
class Pago(Inmutable):
    id_pago = models.AutoField(primary_key=True)
    # El socio que pagó. Las 3 relaciones a Usuario llevan related_name distinto para que Django no las confunda.
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                db_column="id_usuario", related_name="pagos")
    # El administrador que capturó el pago.
    registrado_por = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                       db_column="registrado_por",
                                       related_name="pagos_registrados")
    fecha_pago = models.DateTimeField()
    monto_total_recibido = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=15, choices=MetodoPago.choices)
    referencia = models.CharField(max_length=80, null=True, blank=True)
    # Campos de cancelación: cancelar no borra el recibo, solo lo marca.
    cancelado = models.BooleanField(default=False)
    motivo_cancelacion = models.CharField(max_length=150, null=True, blank=True)
    cancelado_por = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                      db_column="cancelado_por",
                                      related_name="pagos_cancelados",
                                      null=True, blank=True)
    fecha_cancelacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        # Nombre real de la tabla.
        db_table = "pagos"
        constraints = [
            models.CheckConstraint(
                # O los 4 campos de cancelación están vacíos (no cancelado) o los 4 están llenos (cancelado).
                condition=(
                    Q(cancelado=False, motivo_cancelacion__isnull=True,
                      cancelado_por__isnull=True, fecha_cancelacion__isnull=True)
                    | Q(cancelado=True, motivo_cancelacion__isnull=False,
                        cancelado_por__isnull=False, fecha_cancelacion__isnull=False)
                ),
                name="ck_pagos_cancelacion"),
            # El pago debe ser mayor que 0.
            models.CheckConstraint(condition=Q(monto_total_recibido__gt=0),
                                   name="ck_pagos_monto"),
            models.CheckConstraint(condition=Q(metodo_pago__in=MetodoPago.values),
                                   name="ck_pagos_metodo"),
        ]


# DetallePago: a qué cargo se aplicó cada parte del recibo. Un pago puede abonar a varios cargos, una fila por cargo.
class DetallePago(Inmutable):
    id_detalle = models.AutoField(primary_key=True)
    pago = models.ForeignKey(Pago, on_delete=models.PROTECT,
                             db_column="id_pago", related_name="detalles")
    cargo = models.ForeignKey(Cargo, on_delete=models.PROTECT,
                              db_column="id_cargo", related_name="abonos")
    # Cuánto de este pago se abonó a ese cargo.
    monto_abonado = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "detalle_pagos"
        constraints = [
            models.CheckConstraint(condition=Q(monto_abonado__gt=0),
                                   name="ck_detalle_monto"),
        ]