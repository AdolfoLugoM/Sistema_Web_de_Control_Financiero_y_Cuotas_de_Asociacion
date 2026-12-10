from decimal import Decimal
from django.db import models
from django.db.models import F, Q
from usuarios.models import Usuario

# Create your models here.

# Un cargo es lo que el socio debe: la cuota del mes o un cobro extra.
class TipoCargo(models.TextChoices):
    CUOTA_MENSUAL = "CUOTA_MENSUAL", "Cuota mensual"
    EXTRAORDINARIO = "EXTRAORDINARIO", "Extraordinario"

# Estatus según lo pagado: PENDIENTE (nada), PARCIAL (algo), LIQUIDADO (todo).
class EstatusCargo(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    PARCIAL = "PARCIAL", "Parcial"
    LIQUIDADO = "LIQUIDADO", "Liquidado"

class Cargo(models.Model):
    id_cargo = models.AutoField(primary_key=True)
    # PROTECT: no deja borrar un usuario que tenga cargos. related_name='cargos' permite usuario.cargos.
    usuario = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                db_column="id_usuario", related_name="cargos")
    tipo_cargo = models.CharField(max_length=15, choices=TipoCargo.choices)
    concepto = models.CharField(max_length=150)
    # Mes y año solo aplican a la cuota mensual (vacíos en cargos extraordinarios).
    periodo_mes = models.PositiveSmallIntegerField(null=True, blank=True)
    periodo_anio = models.PositiveSmallIntegerField(null=True, blank=True)
    # Lo que debe en total.
    monto_total = models.DecimalField(max_digits=10, decimal_places=2)
    # Lo que ya abonó (empieza en 0).
    monto_pagado = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    # Lo que falta: monto_total - monto_pagado. Lo mantiene el servicio.
    saldo_pendiente = models.DecimalField(max_digits=10, decimal_places=2)
    estatus = models.CharField(max_length=10, choices=EstatusCargo.choices,
                               default=EstatusCargo.PENDIENTE)
    fecha_emision = models.DateField()
    # Opcional.
    fecha_vencimiento = models.DateField(null=True, blank=True)

    class Meta:
        # Nombre real de la tabla.
        db_table = "cargos"
        # Reglas que PostgreSQL hace cumplir. F('columna') compara contra OTRA columna de la misma fila; Q arma la condición.
        constraints = [
            # monto_total debe ser mayor que 0 (gt = mayor que, sin igual).
            models.CheckConstraint(condition=Q(monto_total__gt=0),
                                   name="ck_cargos_monto_total"),
            models.CheckConstraint(
                # Lo pagado va de 0 al monto total: nunca se paga de más.
                condition=Q(monto_pagado__gte=0, monto_pagado__lte=F("monto_total")),
                name="ck_cargos_monto_pagado"),
            models.CheckConstraint(
                # El saldo siempre es total menos pagado.
                condition=Q(saldo_pendiente=F("monto_total") - F("monto_pagado")),
                name="ck_cargos_saldo"),
            models.CheckConstraint(
                # El estatus debe coincidir con lo pagado (no puede decir LIQUIDADO si falta dinero).
                condition=(
                    Q(estatus=EstatusCargo.PENDIENTE, monto_pagado=0)
                    | Q(estatus=EstatusCargo.PARCIAL, monto_pagado__gt=0,
                        monto_pagado__lt=F("monto_total"))
                    | Q(estatus=EstatusCargo.LIQUIDADO, monto_pagado=F("monto_total"))
                ),
                name="ck_cargos_estatus_coherente"),
            models.CheckConstraint(
                # El mes, si existe, va de 1 a 12.
                condition=Q(periodo_mes__isnull=True) | Q(periodo_mes__gte=1, periodo_mes__lte=12),
                name="ck_cargos_mes"),
        ]