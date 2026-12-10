# Sistema Web de Control Financiero y Cuotas de Asociación

API REST (Django + Django REST Framework + PostgreSQL) para gestionar cuotas,
cargos extra, abonos parciales, egresos y corte de caja de una asociación.

## Requisitos
- Python 3.12 o superior
- PostgreSQL con una base de datos vacía llamada `asociacion`

## Instalación
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Configuración (.env)
Crea un archivo `.env` en la raíz (NUNCA lo subas a GitHub) con:
```
SECRET_KEY=pon-aqui-una-clave-larga-y-secreta
DEBUG=True
DB_NAME=asociacion
DB_USER=tu_usuario_postgres
DB_PASSWORD=tu_contraseña
DB_HOST=localhost
DB_PORT=5432
```

## Base de datos y primer administrador
```powershell
python manage.py migrate
python manage.py createsuperuser
```
El superusuario entra con su correo y su contraseña.

## Ejecutar
```powershell
python manage.py runserver
```

## Pruebas
```powershell
python manage.py test
```

## Rutas principales
| Ruta | Quién | Qué hace |
|---|---|---|
| `POST /api/auth/login/` y `/api/auth/logout/` | Todos | Iniciar y cerrar sesión |
| `/api/admin/usuarios/` | Admin | Crear, listar y editar usuarios |
| `/api/admin/cargos/` | Admin | Crear y listar cargos |
| `/api/admin/pagos/` | Admin | Registrar pagos (abonos) y listarlos |
| `/api/admin/pagos/<id>/cancelar/` | Admin | Cancelar un pago con motivo |
| `/api/admin/egresos/` | Admin | Registrar y listar egresos |
| `/api/admin/reportes/corte-caja/` | Admin | Corte de caja por rango de fechas |
| `/api/admin/reportes/corte-caja/csv/` | Admin | Exportar el corte a CSV (abre en Excel) |
| `/api/admin/reportes/fondo/` | Admin | Fondo disponible |
| `/api/mi/cargos/`, `/api/mi/cargos/resumen/`, `/api/mi/pagos/` | Miembro | Solo sus propios datos |

## Seguridad
- Contraseñas con bcrypt.
- Roles: Admin y Miembro. Un miembro recibe 403 en `/api/admin/`.
- Un miembro que pide datos de otro socio recibe 404 (protección IDOR).
- Los pagos son inmutables: se corrigen cancelándolos, no editándolos.
- Registrar un pago es atómico (transacción): si algo falla, no se guarda nada.

## Estructura
`usuarios`, `cargos`, `pagos`, `egresos`, `reportes` (apps) y `core` (errores, dinero, permisos).
Cada app separa `models`, `services` (reglas de negocio), `serializers` y `views`.