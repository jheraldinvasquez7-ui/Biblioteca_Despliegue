# API segura de biblioteca

Proyecto del Taller 2 construido sobre la API de biblioteca del Taller 1. Incluye autenticacion JWT, Argon2, roles, proteccion de prestamos por propiedad, rate limiting y migraciones Alembic.

## Requisitos

- Python 3.12 o superior
- Docker Desktop con el motor iniciado, o PostgreSQL 17

## Instalacion local

1. Cree un entorno virtual e instale las dependencias:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements-dev.txt
   ```

2. Copie `.env.example` a `.env` y genere una clave secreta:

   ```powershell
   Copy-Item .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

   Pegue el valor generado en `SECRET_KEY`. No lo publique ni lo agregue al repositorio.

3. Inicie la base de datos local separada del PostgreSQL anterior:

   ```powershell
   docker compose up -d db
   ```

   El contenedor publica PostgreSQL en `localhost:5433` y usa la base `biblioteca_taller2`.

4. Aplique las migraciones y cree el administrador inicial:

   ```powershell
   alembic upgrade head
   python -m app.scripts.crear_admin
   ```

5. Inicie el servidor:

   ```powershell
   $env:PYTHONIOENCODING = "utf-8"
   fastapi dev app/main.py --no-reload
   ```

En desarrollo, la documentacion queda en <http://127.0.0.1:8000/docs>. La API esta bajo `/api/v1`; salud: `/api/v1/health`.

## Portadas de libros

Configure `CLOUDINARY_URL` en el entorno de la aplicacion para habilitar la carga de portadas. En Render, copie la variable de entorno de Cloudinary directamente en la configuracion del servicio; no la agregue al repositorio. La ruta `PUT /api/v1/libros/{id}/portada` recibe un archivo de formulario llamado `archivo`, permite JPG, PNG y WebP de hasta 5 MB, y requiere un usuario bibliotecario o administrador. La URL resultante se guarda en PostgreSQL como `portada_url`.

Antes de iniciar la aplicacion despues de actualizar, aplique las migraciones con `alembic upgrade head`.

## Migraciones

Cada cambio de esquema debe agregarse en una migracion Alembic nueva, revisarse y aplicarse con `alembic upgrade head`. Para comprobar una migracion de forma reversible en una base vacia: `alembic downgrade base` y despues `alembic upgrade head`. Nunca se usa `Base.metadata.create_all` desde la aplicacion.

Historial actual:

1. `0001_estado_inicial`: tablas de biblioteca del Taller 1.
2. `0002_multa_pagada`: estado de pago de multas y migracion de datos.
3. `0003_usuarios`: usuarios, roles y vinculo opcional con socio.
4. `0004_refresh_tokens`: tokens revocables.
5. `0005_auditoria_prestamos`: usuario que registro cada prestamo.
6. `0006_portadas_libros`: metadatos de portadas.
7. `0007_categorias_iniciales`: agrega 15 categorias iniciales sin duplicar las existentes.
8. `0008_descripcion_libros`: agrega una descripcion opcional para cada libro.

La revision `0007_categorias_iniciales` agrega 15 categorias sin duplicar las existentes al actualizar el esquema. Para que aparezcan en Render, ejecute `alembic upgrade head` desde la carpeta del backend despues de configurar de forma segura su `DATABASE_URL`, o configure ese comando como predespliegue del servicio. La migracion es idempotente y su downgrade conserva las categorias para no borrar datos que ya puedan estar en uso.

Para cargar en una base vacia un catalogo inicial con 25 clasicos, autores, descripciones originales en espanol, categorias y portadas enlazadas desde Open Library, ejecute despues de `alembic upgrade head`:

```powershell
python -m app.scripts.cargar_catalogo_demo
```

El script no agrega datos si ya hay libros en la base, y se puede volver a ejecutar sin duplicar el catalogo. Las portadas se sirven desde Open Library; no se suben a Cloudinary.

Para transferir automaticamente a Cloudinary las portadas externas existentes, configure `CLOUDINARY_URL` en Environment del servicio backend de Render y despliegue los cambios. Al abrir **Gestión de libros** con una cuenta administradora, el frontend detecta las portadas de Open Library pendientes, las importa una por una y actualiza cada registro en PostgreSQL. La ruta de importacion solo admite portadas HTTPS del host de Open Library, requiere rol admin y guarda la URL segura y el identificador de Cloudinary. No hace falta usar la Shell de Render ni la consola local.

## Pruebas

Configure `TEST_DATABASE_URL` con una base desechable cuyo nombre termine en `_test`, por ejemplo `biblioteca_taller2_test`. Las pruebas aplican migraciones y limpian esa base. No use una base con datos reales.

```powershell
pytest --cov=app --cov-report=term-missing
```

## Seguridad y roles

- `socio`: catalogo publico; puede registrar prestamos propios desde el catalogo y consultar sus prestamos e historial de devoluciones.
- `bibliotecario`: gestion de catalogo y socios, prestamos, devoluciones, pagos y reportes.
- `admin`: permisos del bibliotecario, borrado de recursos y gestion de usuarios/roles.
- Registro y login son publicos. Las contrasenas se guardan con Argon2; los JWT duran 15 minutos y los refresh tokens rotan y pueden revocarse.
- Un socio que consulta un prestamo ajeno recibe 404. Los endpoints privados responden 401 con `WWW-Authenticate: Bearer` cuando falta o no sirve el token.

## Conceptos del taller

- **401 y 403:** 401 indica que falta una identidad valida; 403 indica que la identidad existe pero no tiene permiso.
- **Hash y salt:** Argon2 es deliberadamente costoso en CPU y memoria para dificultar ataques de fuerza bruta. La libreria genera una sal aleatoria por hash. MD5, SHA-1 y SHA-256 son demasiado rapidos para almacenar contrasenas.
- **JWT:** tiene encabezado, contenido (claims) y firma. La firma comprueba integridad, pero el contenido no se cifra y no debe incluir secretos. `exp` marca la expiracion.
- **Access/refresh:** el access token dura minutos para limitar el impacto de un robo; el refresh dura mas y se guarda por `jti` para revocarlo. Al renovarlo, el anterior se invalida y se entrega uno nuevo.
- **OAuth2 Password Flow:** `OAuth2PasswordRequestForm` recibe el formulario con `username` (aqui el email) y `password`; `OAuth2PasswordBearer` extrae el Bearer token de las rutas protegidas.
- **Migraciones:** `upgrade` aplica versiones y `downgrade` las revierte. Autogenerate compara metadatos y esquema, pero no genera de forma fiable transformaciones de datos, algunas restricciones ni reglas de negocio; por eso cada revision se revisa.
- **Rate limiting:** limita intentos automatizados de adivinar contrasenas y sobrecargar el registro.
- **CORS:** los navegadores bloquean llamadas entre origenes por defecto; `CORS_ORIGINS` enumera los frontends permitidos y no acepta `*` en produccion.

## Rutas principales

| Rutas | Acceso |
| --- | --- |
| `POST /api/v1/auth/registro`, `POST /auth/login`, `POST /auth/refresh`, `GET /health` | Publico |
| `GET /api/v1/libros`, `/autores`, `/categorias` | Publico |
| Escrituras de libros/autores/categorias | Bibliotecario o admin; borrado solo admin |
| `/api/v1/auth/me`, `/api/v1/socios/me*` | Usuario autenticado; socio limitado a su perfil |
| `/api/v1/socios` | Bibliotecario o admin; perfil individual propio por rutas `/me` |
| `POST /api/v1/socios/me/prestamos` | Socio autenticado; registra un prestamo propio y aplica las reglas de multas, atrasos, disponibilidad y maximo de prestamos |
| `/api/v1/prestamos` | Socio solo propios; bibliotecario/admin todos y operaciones |
| `/api/v1/reportes/*` | Bibliotecario o admin |
| `/api/v1/usuarios*` | Admin |

Los listados usan `{ "items": [], "total": 0, "skip": 0, "limit": 10 }`. El taller recibido desarrolla seis fases aunque su introduccion menciona ocho; los requisitos y entregables enumerados en ese documento se describen aqui.
