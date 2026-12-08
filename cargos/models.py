from decimal import Decimal
from django.db import models
from django.db.models import F, Q
from usuarios.models import Usuario

# Create your models here.

class TipoCargo(models.TextChoices):
    CUOTA_MENSUAL = "CUOTA_MENSUAL", "Cuota mensual"
    EXTRAORDINARIO = "EXTRAORDINARIO", "Extraordinario"

class EstatusCargo(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    PARCIAL = "PARCIAL", "Parcial"
    LIQUIDADO = "LIQUIDADO", "Liquidado"

class Cargo(models.Model):
    id_cargo = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                db_column="id_usuario", related_name="cargos")
    tipo_cargo = models.CharField(max_length=15, choices=TipoCargo.choices)
    concepto = models.CharField(max_length=150)
    periodo_mes = models.PositiveSmallIntegerField(null=True, blank=True)
    periodo_anio = models.PositiveSmallIntegerField(null=True, blank=True)
    monto_total = models.DecimalField(max_digits=10, decimal_places=2)
    monto_pagado = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    saldo_pendiente = models.DecimalField(max_digits=10, decimal_places=2)
    estatus = models.CharField(max_length=10, choices=EstatusCargo.choices,
                               default=EstatusCargo.PENDIENTE)
    fecha_emision = models.DateField()
    fecha_vencimiento = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "cargos"
        constraints = [
            models.CheckConstraint(condition=Q(monto_total__gt=0),
                                   name="ck_cargos_monto_total"),
            models.CheckConstraint(
                condition=Q(monto_pagado__gte=0, monto_pagado__lte=F("monto_total")),
                name="ck_cargos_monto_pagado"),
            models.CheckConstraint(
                condition=Q(saldo_pendiente=F("monto_total") - F("monto_pagado")),
                name="ck_cargos_saldo"),
            models.CheckConstraint(
                condition=(
                    Q(estatus=EstatusCargo.PENDIENTE, monto_pagado=0)
                    | Q(estatus=EstatusCargo.PARCIAL, monto_pagado__gt=0,
                        monto_pagado__lt=F("monto_total"))
                    | Q(estatus=EstatusCargo.LIQUIDADO, monto_pagado=F("monto_total"))
                ),
                name="ck_cargos_estatus_coherente"),
            models.CheckConstraint(
                condition=Q(periodo_mes__isnull=True) | Q(periodo_mes__gte=1, periodo_mes__lte=12),
                name="ck_cargos_mes"),
        ]