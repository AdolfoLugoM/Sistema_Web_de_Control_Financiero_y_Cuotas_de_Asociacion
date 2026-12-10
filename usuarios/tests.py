from datetime import date
from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from cargos import services as servicios_cargos
from cargos.models import TipoCargo
from usuarios.models import Rol, Usuario


class ApiSeguridadTests(TestCase):
    def setUp(self):
        # Un admin, dos socios y un cargo para cada socio
        self.admin = Usuario.objects.create_user(
            correo="admin@test.com", password="Prueba12345",
            nombre_completo="Admin", rol=Rol.ADMIN)
        self.socio = Usuario.objects.create_user(
            correo="socio@test.com", password="Prueba12345",
            nombre_completo="Socio", numero_socio="001")
        self.otro = Usuario.objects.create_user(
            correo="otro@test.com", password="Prueba12345",
            nombre_completo="Otro", numero_socio="002")
        self.cargo_socio = self._cargo(self.socio)
        self.cargo_otro = self._cargo(self.otro)

    def _cargo(self, miembro):
        return servicios_cargos.crear_cargo(
            admin=self.admin, miembro=miembro, tipo_cargo=TipoCargo.CUOTA_MENSUAL,
            concepto="Cuota diciembre", monto_total=Decimal("500.00"),
            fecha_emision=date(2026, 12, 1), periodo_mes=12, periodo_anio=2026)

    def _cliente(self, usuario=None):
        # Cliente de la API; si se da un usuario, ya viene con sesión iniciada
        c = APIClient()
        if usuario:
            c.force_login(usuario)
        return c

    # ---------- Login ----------
    def test_login_correcto(self):
        r = self._cliente().post("/api/auth/login/", {
            "correo": "socio@test.com", "password": "Prueba12345"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["rol"], "MIEMBRO")

    def test_login_con_password_incorrecta(self):
        r = self._cliente().post("/api/auth/login/", {
            "correo": "socio@test.com", "password": "mala"}, format="json")
        self.assertEqual(r.status_code, 401)

    def test_usuario_dado_de_baja_no_puede_entrar(self):
        self.socio.activo = False
        self.socio.save()
        r = self._cliente().post("/api/auth/login/", {
            "correo": "socio@test.com", "password": "Prueba12345"}, format="json")
        self.assertEqual(r.status_code, 401)

    # ---------- Roles (RBAC) ----------
    def test_sin_sesion_no_entra_a_nada(self):
        for ruta in ("/api/mi/cargos/", "/api/admin/cargos/", "/api/admin/usuarios/"):
            r = self._cliente().get(ruta)
            self.assertIn(r.status_code, (401, 403), ruta)

    def test_miembro_recibe_403_en_rutas_admin(self):
        c = self._cliente(self.socio)
        for ruta in ("/api/admin/cargos/", "/api/admin/usuarios/",
                     "/api/admin/pagos/", "/api/admin/reportes/fondo/"):
            self.assertEqual(c.get(ruta).status_code, 403, ruta)

    def test_miembro_no_puede_crear_usuarios(self):
        r = self._cliente(self.socio).post("/api/admin/usuarios/", {}, format="json")
        self.assertEqual(r.status_code, 403)

    def test_admin_si_entra_a_rutas_admin(self):
        c = self._cliente(self.admin)
        for ruta in ("/api/admin/cargos/", "/api/admin/usuarios/",
                     "/api/admin/reportes/fondo/"):
            self.assertEqual(c.get(ruta).status_code, 200, ruta)

    # ---------- IDOR (ver datos de otro socio) ----------
    def test_socio_solo_ve_sus_cargos(self):
        r = self._cliente(self.socio).get("/api/mi/cargos/")
        self.assertEqual(r.status_code, 200)
        ids = [c["id_cargo"] for c in r.json()]
        self.assertEqual(ids, [self.cargo_socio.id_cargo])

    def test_cargo_ajeno_da_404(self):
        c = self._cliente(self.socio)
        self.assertEqual(
            c.get(f"/api/mi/cargos/{self.cargo_socio.id_cargo}/").status_code, 200)
        self.assertEqual(
            c.get(f"/api/mi/cargos/{self.cargo_otro.id_cargo}/").status_code, 404)

    def test_miembro_no_puede_modificar_en_mi(self):
        r = self._cliente(self.socio).post("/api/mi/cargos/", {}, format="json")
        self.assertIn(r.status_code, (403, 405))