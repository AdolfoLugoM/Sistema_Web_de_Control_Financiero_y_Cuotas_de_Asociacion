# Sistema Web de Control Financiero y Cuotas de Asociación

Aplicación web para gestionar las finanzas de una asociación: cuotas mensuales, cargos extraordinarios,
abonos parciales con estatus, egresos y corte de caja por rango de fechas (con exportación a CSV/Excel).

- **Backend:** API REST con Django + Django REST Framework + PostgreSQL.
- **Frontend:** HTML, CSS y JavaScript simples, servidos por el mismo Django (no necesita Node ni otro servidor).

## Estructura del proyecto
```
Sistema_Web_.../
  Backend/            API en Django (manage.py, config, apps y pruebas)
    config/           ajustes y rutas principales
    core/             errores, manejo de dinero y permisos
    usuarios/ cargos/ pagos/ egresos/ reportes/
                      cada app separa models, services (reglas de negocio),
                      serializers y views
  Frontend/
    index.html        inicio de sesión
    panel.html        panel del administrador (con sidebar)
    mi.html           página del socio (solo lectura de sus datos)
    CSS/ JS/          estilos y scripts
  README.md
```

## Requisitos
- Python 3.12 o superior
- PostgreSQL con una base de datos vacía llamada `asociacion`

## Instalación
Todos los comandos de Django se corren **dentro de la carpeta `Backend`**.
```powershell
cd Backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Configuración (.env)
Crea un archivo `.env` dentro de `Backend/` (NUNCA lo subas a GitHub) con:
```
SECRET_KEY=pon-aqui-una-clave-larga-y-secreta
DEBUG=True
DB_NAME=asociacion
DB_USER=tu_usuario_postgres
DB_PASSWORD=tu_contraseña
DB_HOST=localhost
DB_PORT=5432
```
`DEBUG=True` es necesario para que Django sirva el CSS y el JavaScript del frontend con `runserver`.

## Base de datos y primer administrador
```powershell
python manage.py migrate
python manage.py createsuperuser
```
El administrador entra con su **correo** y su contraseña.

## Ejecutar
```powershell
python manage.py runserver
```
Abre http://127.0.0.1:8000/ e inicia sesión. Según el rol, el sistema te lleva a:
- **Administrador:** `/panel/`
- **Miembro (socio):** `/mi/`

## Qué se puede hacer
**Administrador** (menú lateral del panel):
- **Resumen:** total recaudado, total gastado y saldo disponible del fondo.
- **Cargos:** crear cargos (cuota mensual o extraordinario) para un socio y ver su estatus (PENDIENTE, PARCIAL, LIQUIDADO).
- **Pagos:** registrar abonos a uno o varios cargos de un socio y cancelar un pago indicando el motivo
  (la cancelación regresa el saldo al cargo; los pagos guardados no se editan).
- **Egresos:** registrar y consultar los gastos.
- **Corte de caja:** elegir un rango de fechas, ver saldo inicial, ingresos, egresos, flujo neto, saldo final
  y desgloses; descargar el corte en CSV (se abre en Excel).
- **Usuarios:** crear usuarios, y dar de baja o reactivar (un usuario dado de baja no puede entrar).

**Miembro:** ve su saldo pendiente, sus cargos y sus pagos (solo los suyos).

Detalles de la interfaz: al hacer clic en la etiqueta del perfil (esquina inferior izquierda) se cierra la sesión
con confirmación, y el botón de luna/sol cambia entre tema claro y oscuro.

## Pruebas automáticas
```powershell
python manage.py test
```
Cubren las reglas de pagos (abonos parciales, no pagar de más, cancelación, atomicidad) y la seguridad de la API
(login, roles, protección IDOR y usuarios dados de baja).

## Rutas de la API
| Ruta | Quién | Qué hace |
|---|---|---|
| `POST /api/auth/login/` y `/api/auth/logout/` | Todos | Iniciar y cerrar sesión |
| `/api/admin/usuarios/` y `/api/admin/usuarios/<id>/` | Admin | Crear, listar y editar usuarios (baja/reactivar) |
| `/api/admin/cargos/` | Admin | Crear y listar cargos |
| `/api/admin/pagos/` | Admin | Registrar pagos (abonos) y listarlos |
| `/api/admin/pagos/<id>/cancelar/` | Admin | Cancelar un pago con motivo |
| `/api/admin/egresos/` | Admin | Registrar y listar egresos |
| `/api/admin/reportes/corte-caja/?desde=&hasta=` | Admin | Corte de caja por rango de fechas |
| `/api/admin/reportes/corte-caja/csv/?desde=&hasta=` | Admin | Exportar el corte a CSV |
| `/api/admin/reportes/fondo/` | Admin | Fondo disponible |
| `/api/mi/cargos/`, `/api/mi/cargos/resumen/`, `/api/mi/cargos/<id>/`, `/api/mi/pagos/` | Miembro | Solo sus propios datos |

## Seguridad
- Contraseñas con bcrypt.
- Roles: Administrador y Miembro. Un miembro recibe 403 en `/api/admin/`.
- Un miembro que pide datos de otro socio recibe 404 (protección contra IDOR): la API siempre filtra por el usuario de la sesión.
- Autenticación por sesión con protección CSRF.
- Los pagos son inmutables: se corrigen cancelándolos, no editándolos.
- Registrar o cancelar un pago es atómico (transacción): si algo falla, no se guarda nada.
- El archivo `.env` está en `.gitignore` y no se sube al repositorio.

## Cambiar la contraseña de un usuario
Por ahora se hace desde la terminal, dentro de `Backend`:
```powershell
python manage.py changepassword correo@ejemplo.com
```
