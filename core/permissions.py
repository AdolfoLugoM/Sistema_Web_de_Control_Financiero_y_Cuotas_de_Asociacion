from rest_framework.permissions import BasePermission

from usuarios.models import Rol


# DRF ejecuta has_permission antes de cada vista; si devuelve False responde 403. IsAdmin: solo rol ADMIN.
class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.rol == Rol.ADMIN)


# IsMiembro: solo rol MIEMBRO y únicamente para leer (GET/HEAD/OPTIONS); nunca crea, edita ni borra.
class IsMiembro(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated
                    and request.user.rol == Rol.MIEMBRO
                    and request.method in ("GET", "HEAD", "OPTIONS"))