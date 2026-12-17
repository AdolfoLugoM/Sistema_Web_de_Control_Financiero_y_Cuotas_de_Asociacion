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

## Guía de instalación y configuración (desde cero)
Estos pasos están pensados para Windows (PowerShell). Siguiéndolos en orden, el sistema queda corriendo
en tu computadora con su base de datos en PostgreSQL.

### 1. Instalar lo necesario
- **Python 3.12 o superior** desde https://www.python.org/downloads/. En el instalador marca la casilla
  **"Add python.exe to PATH"**.
- **PostgreSQL** desde https://www.postgresql.org/download/windows/. Durante la instalación te pide una
  contraseña para el usuario `postgres`: **anótala**, la vas a usar en el archivo `.env`. Deja el puerto en `5432`.
  El instalador incluye **pgAdmin** y la consola **SQL Shell (psql)**.
- **Git** (opcional, solo para clonar el repositorio) desde https://git-scm.com/.

Para comprobar que quedaron instalados, abre una terminal nueva y escribe:
```powershell
python --version
```

### 2. Descargar el proyecto
```powershell
git clone https://github.com/AdolfoLugoM/Sistema_Web_de_Control_Financiero_y_Cuotas_de_Asociacion.git
cd Sistema_Web_de_Control_Financiero_y_Cuotas_de_Asociacion
```
(O descarga el ZIP desde GitHub con **Code → Download ZIP** y descomprímelo.)

### 3. Crear la base de datos `asociacion`
La base de datos debe existir **vacía**; las tablas las crea Django en el paso 7.

**Opción A: con SQL Shell (psql).** Ábrelo desde el menú Inicio, presiona Enter en Server, Database, Port y
Username (deja los valores por defecto), escribe la contraseña de `postgres` y luego:
```sql
CREATE DATABASE asociacion;
```
Para salir escribe `\q`.

**Opción B: con pgAdmin.** Conéctate al servidor, clic derecho en **Databases → Create → Database...**,
escribe `asociacion` en *Database* y guarda.

> Si prefieres no usar el usuario `postgres`, puedes crear uno propio, por ejemplo:
> `CREATE USER asociacion_app WITH PASSWORD 'tu_contraseña' CREATEDB;` y luego
> `CREATE DATABASE asociacion OWNER asociacion_app;`. El permiso `CREATEDB` hace falta para correr
> las pruebas automáticas (Django crea una base temporal `test_asociacion`).

### 4. Crear el entorno virtual e instalar dependencias
Todos los comandos de Django se corren **dentro de la carpeta `Backend`**.
```powershell
cd Backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Cuando el entorno está activo, la terminal muestra `(venv)` al inicio de la línea. Cada vez que abras una
terminal nueva para trabajar en el proyecto, entra a `Backend` y vuelve a correr `venv\Scripts\activate`.

<<<<<<< HEAD
> Si PowerShell dice que la ejecución de scripts está deshabilitada, corre una sola vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a activar el entorno.

### 5. Crear el archivo `.env`
Crea un archivo llamado exactamente `.env` dentro de `Backend/` (junto a `manage.py`) con este contenido,
cambiando los valores por los tuyos:
=======
## Configuración (.env)
Crea un archivo `.env` dentro de `Backend/` con:
>>>>>>> b2a549e4ed585a6084c03397bf95c8715da30cb6
```
SECRET_KEY=pon-aqui-una-clave-larga-y-secreta
DEBUG=True
DB_NAME=asociacion
DB_USER=postgres
DB_PASSWORD=la_contraseña_que_pusiste_al_instalar_postgresql
DB_HOST=localhost
DB_PORT=5432
```
- `SECRET_KEY`: puedes generar una con
  `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`.
- `DEBUG=True` es necesario para que Django sirva el CSS y el JavaScript del frontend con `runserver`.
- El archivo `.env` está en `.gitignore`: nunca se sube al repositorio.

### 6. Verificar la configuración
```powershell
python manage.py check
```
Debe responder `System check identified no issues (0 silenced).` Si aparece un error de conexión a la base
de datos, revisa que PostgreSQL esté encendido y que el usuario, la contraseña y el nombre de la BD del
`.env` sean correctos.

### 7. Crear las tablas (migraciones)
```powershell
python manage.py migrate
```
Esto crea en la base `asociacion` las tablas `usuarios`, `cargos`, `pagos`, `detalle_pagos` y `egresos`
(más las internas de Django). No se necesita correr ningún script `.sql` a mano.

### 8. Crear el primer administrador
```powershell
python manage.py createsuperuser
```
Te pide **correo**, **nombre completo** y **contraseña**. Este usuario tiene el rol de Administrador y entra
al sistema con su correo y su contraseña. Los demás usuarios (socios u otros administradores) se crean
después desde el panel, en la sección **Usuarios**.

### 9. Ejecutar el sistema
```powershell
python manage.py runserver
```
Deja esa terminal abierta mientras usas el sistema (para detenerlo presiona `Ctrl + C`).
No hay que levantar el frontend por separado: Django lo sirve en la misma dirección.

### 10. Entrar al sistema
Abre http://127.0.0.1:8000/ en el navegador e inicia sesión con el correo y la contraseña del administrador.
Según el rol, el sistema te lleva a:
- **Administrador:** `/panel/`
- **Miembro (socio):** `/mi/`

Para probar la vista de socio: desde el panel, en **Usuarios**, crea un usuario con rol Miembro, cierra sesión
y entra con ese correo.

### 11. Correr las pruebas automáticas (opcional)
Con el entorno activo y dentro de `Backend`:
```powershell
python manage.py test
```
Django crea una base temporal `test_asociacion`, corre las pruebas y la borra al terminar (por eso el usuario
de PostgreSQL necesita permiso para crear bases de datos; `postgres` ya lo tiene). Cubren las reglas de pagos
(abonos parciales, no pagar de más, cancelación, atomicidad) y la seguridad de la API (login, roles,
protección IDOR y usuarios dados de baja).

### Uso diario (después de la primera instalación)
```powershell
cd Backend
venv\Scripts\activate
python manage.py runserver
```
Y abre http://127.0.0.1:8000/.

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

