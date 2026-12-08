from django.db import models
from decimal import Decimal
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db.models import Q

# Create your models here.

class Rol(models.TextChoices):
    ADMIN = "ADMIN", "Administrador"
    MIEMBRO = "MIEMBRO", "Miembro"

class UsuarioManager(BaseUserManager):
    def create_user(self, correo, password=None, **extra):
        if not correo:
            raise ValueError("El correo es obligatorio")
        usuario = self.model(correo=self.normalize_email(correo).lower(), **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, correo, password=None, **extra):
        extra.setdefault("rol", Rol.ADMIN)
        return self.create_user(correo, password, **extra)

class Usuario(AbstractBaseUser):
    id_usuario = models.AutoField(primary_key=True)
    numero_socio = models.CharField(max_length=20, unique=True, null=True, blank=True)
    nombre_completo = models.CharField(max_length=120)
    correo = models.EmailField(max_length=100, unique=True)
    password = models.CharField(max_length=255, db_column="password_hash")
    rol = models.CharField(max_length=10, choices=Rol.choices, default=Rol.MIEMBRO)
    cuota_mensual_base = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    objects = UsuarioManager()
    USERNAME_FIELD = "correo"
    REQUIRED_FIELDS = ["nombre_completo"]

    class Meta:
        db_table = "usuarios"
        constraints = [
            models.CheckConstraint(condition=Q(rol__in=Rol.values),
                                   name="ck_usuarios_rol"),
            models.CheckConstraint(condition=Q(cuota_mensual_base__gte=0),
                                   name="ck_usuarios_cuota"),
        ]

    @property
    def is_active(self): # pyright: ignore[reportIncompatibleVariableOverride]
        return self.activo

    @property
    def es_admin(self):
        return self.rol == Rol.ADMIN
