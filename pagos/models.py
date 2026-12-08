from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from usuarios.models import Usuario
from cargos.models import Cargo

class MetodoPago(models.TextChoices):
    EFECTIVO = "EFECTIVO", "Efectivo"
    TRANSFERENCIA = "TRANSFERENCIA", "Transferencia"
    TARJETA = "TARJETA", "Tarjeta"


class Inmutable(models.Model):
    """Permite crear, pero nunca editar ni borrar."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError(f"{self.__class__.__name__} es inmutable")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(f"{self.__class__.__name__} es inmutable")


class Pago(Inmutable):
    id_pago = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                db_column="id_usuario", related_name="pagos")
    registrado_por = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                       db_column="registrado_por",
                                       related_name="pagos_registrados")
    fecha_pago = models.DateTimeField()
    monto_total_recibido = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=15, choices=MetodoPago.choices)
    referencia = models.CharField(max_length=80, null=True, blank=True)
    cancelado = models.BooleanField(default=False)
    motivo_cancelacion = models.CharField(max_length=150, null=True, blank=True)
    cancelado_por = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                      db_column="cancelado_por",
                                      related_name="pagos_cancelados",
                                      null=True, blank=True)
    fecha_cancelacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "pagos"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(cancelado=False, motivo_cancelacion__isnull=True,
                      cancelado_por__isnull=True, fecha_cancelacion__isnull=True)
                    | Q(cancelado=True, motivo_cancelacion__isnull=False,
                        cancelado_por__isnull=False, fecha_cancelacion__isnull=False)
                ),
                name="ck_pagos_cancelacion"),
            models.CheckConstraint(condition=Q(monto_total_recibido__gt=0),
                                   name="ck_pagos_monto"),
            models.CheckConstraint(condition=Q(metodo_pago__in=MetodoPago.values),
                                   name="ck_pagos_metodo"),
        ]


class DetallePago(Inmutable):
    id_detalle = models.AutoField(primary_key=True)
    pago = models.ForeignKey(Pago, on_delete=models.PROTECT,
                             db_column="id_pago", related_name="detalles")
    cargo = models.ForeignKey(Cargo, on_delete=models.PROTECT,
                              db_column="id_cargo", related_name="abonos")
    monto_abonado = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "detalle_pagos"
        constraints = [
            models.CheckConstraint(condition=Q(monto_abonado__gt=0),
                                   name="ck_detalle_monto"),
        ]