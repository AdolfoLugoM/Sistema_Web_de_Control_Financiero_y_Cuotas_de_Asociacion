from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from core.exceptions import ReglaNegocioError
from egresos.models import Egreso
from pagos.models import DetallePago, Pago

CERO = Decimal("0.00")


# Sum devuelve None si no hay filas; Coalesce lo cambia por 0.00.
def _suma(qs, campo):
    return qs.aggregate(t=Coalesce(Sum(campo), CERO))["t"]


# Fondo = lo recaudado (pagos NO cancelados) menos lo gastado (egresos). Solo lee datos.
def fondo_disponible() -> dict:
    recaudado = _suma(Pago.objects.filter(cancelado=False), "monto_total_recibido")
    gastado = _suma(Egreso.objects.all(), "monto")
    # Saldo final = saldo inicial + ingresos - egresos.
    return {"total_recaudado": recaudado, "total_gastado": gastado,
            "saldo_disponible": recaudado - gastado}


# Convierte una fecha a medianoche en hora local, con zona horaria (necesario porque USE_TZ = True).
def _inicio_dia(d: date) -> datetime:
    # Medianoche en hora local (TIME_ZONE = America/Mexico_City)
    return timezone.make_aware(datetime.combine(d, time.min))


# Corte de caja de la fecha X a la fecha Y.
def calcular_corte_caja(fecha_x: date, fecha_y: date) -> dict:
    if fecha_y < fecha_x:
        raise ReglaNegocioError("La fecha final no puede ser menor a la inicial")
    # desde = 00:00 de X; hasta = 00:00 del día DESPUÉS de Y. Con >= desde y < hasta se incluye completo el último día.
    desde = _inicio_dia(fecha_x)
    hasta = _inicio_dia(fecha_y + timedelta(days=1))

    # Saldo inicial: todo lo recaudado menos lo gastado ANTES de la fecha X.
    saldo_inicial = (
        _suma(Pago.objects.filter(cancelado=False, fecha_pago__lt=desde),
              "monto_total_recibido")
        - _suma(Egreso.objects.filter(fecha_egreso__lt=desde), "monto")
    )
    # Pagos y egresos del rango (sin pagos cancelados).
    pagos = Pago.objects.filter(cancelado=False, fecha_pago__gte=desde,
                                fecha_pago__lt=hasta)
    egresos = Egreso.objects.filter(fecha_egreso__gte=desde, fecha_egreso__lt=hasta)
    ingresos = _suma(pagos, "monto_total_recibido")
    gastos = _suma(egresos, "monto")

    return {
        "fecha_inicio": fecha_x, "fecha_fin": fecha_y,
        "saldo_inicial": saldo_inicial,
        "total_ingresos": ingresos,
        "total_egresos": gastos,
        "flujo_neto": ingresos - gastos,
        "saldo_final": saldo_inicial + ingresos - gastos,
        # values(...).annotate(Sum(...)) funciona como GROUP BY: agrupa y suma por método, miembro, concepto y categoría.
        "ingresos_por_metodo": list(
            pagos.values("metodo_pago").annotate(total=Sum("monto_total_recibido"))),
        "ingresos_por_miembro": list(
            pagos.values("usuario__numero_socio", "usuario__nombre_completo")
            .annotate(total=Sum("monto_total_recibido"))),
        "ingresos_por_concepto": list(
            DetallePago.objects.filter(pago__in=pagos)
            .values("cargo__tipo_cargo", "cargo__concepto")
            .annotate(total=Sum("monto_abonado"))),
        "egresos_por_categoria": list(
            egresos.values("categoria").annotate(total=Sum("monto"))),
    }