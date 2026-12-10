from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from cargos import services as servicios_cargos
from cargos.models import EstatusCargo, TipoCargo
from core.exceptions import ReglaNegocioError
from usuarios.models import Rol, Usuario
from . import services
from .models import Pago


class PagosServiceTests(TestCase):
    def setUp(self):
        # Se ejecuta antes de cada prueba: crea un admin, dos socios y un cargo de $500
        self.admin = Usuario.objects.create_user(
            correo="admin@test.com", password="Prueba12345",
            nombre_completo="Admin", rol=Rol.ADMIN)
        self.miembro = Usuario.objects.create_user(
            correo="socio@test.com", password="Prueba12345",
            nombre_completo="Socio", numero_socio="001")
        self.otro = Usuario.objects.create_user(
            correo="otro@test.com", password="Prueba12345",
            nombre_completo="Otro", numero_socio="002")
        self.cargo = self._crear_cargo(self.miembro, "500.00")

    def _crear_cargo(self, miembro, monto):
        return servicios_cargos.crear_cargo(
            admin=self.admin, miembro=miembro, tipo_cargo=TipoCargo.CUOTA_MENSUAL,
            concepto="Cuota diciembre", monto_total=Decimal(monto),
            fecha_emision=date(2026, 12, 1), periodo_mes=12, periodo_anio=2026)

    def _pagar(self, monto, cargo=None, admin=None):
        cargo = cargo or self.cargo
        return services.registrar_pago(
            admin=admin or self.admin, miembro=cargo.usuario, metodo_pago="EFECTIVO",
            aplicaciones=[services.Aplicacion(cargo.id_cargo, Decimal(monto))])

    def test_abono_parcial_deja_el_cargo_en_parcial(self):
        self._pagar("200.00")
        self.cargo.refresh_from_db()
        self.assertEqual(self.cargo.monto_pagado, Decimal("200.00"))
        self.assertEqual(self.cargo.saldo_pendiente, Decimal("300.00"))
        self.assertEqual(self.cargo.estatus, EstatusCargo.PARCIAL)

    def test_pago_completo_deja_el_cargo_liquidado(self):
        self._pagar("500.00")
        self.cargo.refresh_from_db()
        self.assertEqual(self.cargo.saldo_pendiente, Decimal("0.00"))
        self.assertEqual(self.cargo.estatus, EstatusCargo.LIQUIDADO)

    def test_no_se_puede_pagar_de_mas(self):
        with self.assertRaises(ReglaNegocioError):
            self._pagar("600.00")
        # No se guardó nada: ni recibo ni cambios en el cargo
        self.assertEqual(Pago.objects.count(), 0)
        self.cargo.refresh_from_db()
        self.assertEqual(self.cargo.estatus, EstatusCargo.PENDIENTE)

    def test_si_un_abono_falla_no_se_guarda_ninguno(self):
        cargo2 = self._crear_cargo(self.miembro, "100.00")
        with self.assertRaises(ReglaNegocioError):
            services.registrar_pago(
                admin=self.admin, miembro=self.miembro, metodo_pago="EFECTIVO",
                aplicaciones=[services.Aplicacion(self.cargo.id_cargo, Decimal("50.00")),
                              services.Aplicacion(cargo2.id_cargo, Decimal("999.00"))])
        self.assertEqual(Pago.objects.count(), 0)
        self.cargo.refresh_from_db()
        self.assertEqual(self.cargo.monto_pagado, Decimal("0.00"))

    def test_un_miembro_no_puede_registrar_pagos(self):
        with self.assertRaises(ReglaNegocioError):
            self._pagar("100.00", admin=self.miembro)

    def test_no_se_puede_abonar_a_un_cargo_de_otro_socio(self):
        # Protección contra IDOR: el cargo es del socio, pero se intenta con "otro"
        with self.assertRaises(ReglaNegocioError):
            services.registrar_pago(
                admin=self.admin, miembro=self.otro, metodo_pago="EFECTIVO",
                aplicaciones=[services.Aplicacion(self.cargo.id_cargo, Decimal("100.00"))])

    def test_cancelar_pago_regresa_el_saldo_al_cargo(self):
        pago = self._pagar("200.00")
        services.cancelar_pago(admin=self.admin, pago_id=pago.id_pago, motivo="Error")
        self.cargo.refresh_from_db()
        self.assertEqual(self.cargo.monto_pagado, Decimal("0.00"))
        self.assertEqual(self.cargo.estatus, EstatusCargo.PENDIENTE)
        pago.refresh_from_db()
        self.assertTrue(pago.cancelado)   # el recibo se conserva, solo se marca

    def test_no_se_puede_cancelar_dos_veces(self):
        pago = self._pagar("200.00")
        services.cancelar_pago(admin=self.admin, pago_id=pago.id_pago, motivo="Error")
        with self.assertRaises(ReglaNegocioError):
            services.cancelar_pago(admin=self.admin, pago_id=pago.id_pago, motivo="Otra vez")

    def test_un_pago_guardado_no_se_puede_editar(self):
        pago = self._pagar("100.00")
        pago.metodo_pago = "TARJETA"
        with self.assertRaises(ValidationError):
            pago.save()