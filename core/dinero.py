from decimal import Decimal
from cargos.models import EstatusCargo


# Única regla del estatus de un cargo. Está en un solo lugar para que registrar y cancelar pagos usen la misma lógica.
def calcular_estatus(monto_total: Decimal, monto_pagado: Decimal) -> str:
    if monto_pagado == 0:
        return EstatusCargo.PENDIENTE
    if monto_pagado < monto_total:
        return EstatusCargo.PARCIAL
    return EstatusCargo.LIQUIDADO