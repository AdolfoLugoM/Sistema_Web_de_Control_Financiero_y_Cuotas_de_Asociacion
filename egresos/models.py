from django.db import models
from django.db.models import Q
from usuarios.models import Usuario


class Egreso(models.Model):
    id_egreso = models.AutoField(primary_key=True)
    registrado_por = models.ForeignKey(Usuario, on_delete=models.PROTECT,
                                       db_column="registrado_por",
                                       related_name="egresos")
    concepto = models.CharField(max_length=150)
    categoria = models.CharField(max_length=60)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_egreso = models.DateTimeField()
    comprobante_ref = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = "egresos"
        constraints = [
            models.CheckConstraint(condition=Q(monto__gt=0),
                                   name="ck_egresos_monto"),
        ]