from django.db import models
from decimal import Decimal
from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db.models import Q

# Create your models here.

# Rol: lista cerrada de valores permitidos. Lo primero se guarda en la BD, lo segundo es el texto que se muestra.
class Rol(models.TextChoices):
    ADMIN = "ADMIN", "Administrador"
    MIEMBRO = "MIEMBRO", "Miembro"

# El Manager sabe CREAR usuarios; Django lo usa en createsuperuser.
class UsuarioManager(BaseUserManager):
    def create_user(self, correo, password=None, **extra):
        if not correo:
            raise ValueError("El correo es obligatorio")
        # normalize_email arregla el dominio y .lower() evita duplicados por mayúsculas.
        usuario = self.model(correo=self.normalize_email(correo).lower(), **extra)
        # set_password nunca guarda la contraseña en texto: guarda su hash.
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, correo, password=None, **extra):
        # El superusuario siempre es ADMIN.
        extra.setdefault("rol", Rol.ADMIN)
        return self.create_user(correo, password, **extra)

# AbstractBaseUser trae lo mínimo para el login (password y last_login).
class Usuario(AbstractBaseUser):
    id_usuario = models.AutoField(primary_key=True)
    numero_socio = models.CharField(max_length=20, unique=True, null=True, blank=True)
    nombre_completo = models.CharField(max_length=120)
    correo = models.EmailField(max_length=100, unique=True)
    # Django exige llamarlo 'password', pero la columna en la BD es password_hash (como pide el documento).
    password = models.CharField(max_length=255, db_column="password_hash")
    rol = models.CharField(max_length=10, choices=Rol.choices, default=Rol.MIEMBRO)
    cuota_mensual_base = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    activo = models.BooleanField(default=True)
    # auto_now_add: se llena sola al crear el registro.
    fecha_registro = models.DateTimeField(auto_now_add=True)

    objects = UsuarioManager()
    # Se inicia sesión con el correo.
    USERNAME_FIELD = "correo"
    # Campos que pide createsuperuser además del correo y la contraseña.
    REQUIRED_FIELDS = ["nombre_completo"]

    class Meta:
        # Nombre real de la tabla en PostgreSQL.
        db_table = "usuarios"
        # Reglas que PostgreSQL hace cumplir aunque falle el código.
        constraints = [
            models.CheckConstraint(condition=Q(rol__in=Rol.values),
                                   name="ck_usuarios_rol"),
            models.CheckConstraint(condition=Q(cuota_mensual_base__gte=0),
                                   name="ck_usuarios_cuota"),
        ]

    @property
    # Django usa is_active para permitir el login; lo ligamos a 'activo' para que un socio dado de baja no pueda entrar.
    def is_active(self): # pyright: ignore[reportIncompatibleVariableOverride]
        return self.activo

    @property
    # Atajo que usan los servicios para saber si es administrador.
    def es_admin(self):
        return self.rol == Rol.ADMIN
