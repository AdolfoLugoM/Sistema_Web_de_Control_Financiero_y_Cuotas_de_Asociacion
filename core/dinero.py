from decimal import Decimal
from cargos.models import EstatusCargo


# Única regla del estatus de un cargo. Está en un solo lugar para que registrar y cancelar pagos usen la misma lógica.
def calcular_estatus(monto_total: Decimal, monto_pagado: Decimal) -> str:
    if monto_pagado == 0:
        return EstatusCargo.PENDIENTE
    if monto_pagado < monto_total:
        return EstatusCargo.PARCIAL
    return EstatusCargo.LIQUIDADO

def decimales_a_texto(dato):
    """Convierte todos los Decimal de un dict/lista a texto con 2 decimales."""
    if isinstance(dato, Decimal):
        return f"{dato:.2f}"
    if isinstance(dato, dict):
        return {k: decimales_a_texto(v) for k, v in dato.items()}
    if isinstance(dato, list):
        return [decimales_a_texto(v) for v in dato]
    return dato