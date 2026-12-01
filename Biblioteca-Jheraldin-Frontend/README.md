# Biblioteca Jheraldin — Frontend Vue 3

Interfaz visual organizada por vistas y componentes. Todo el contenido visible está en español.

## Estructura

- `src/views/public/`: Inicio, catálogo, información, acceso e inscripción.
- `src/views/admin/`: Resumen, libros, autores, categorías, socios, préstamos, reportes y usuarios.
- `src/components/`: encabezado, pie de página, tarjetas y elementos reutilizables.
- `src/layouts/`: estructura pública y panel administrativo.
- `src/router/`: navegación con Vue Router.
- `src/services/api.js`: cliente HTTP, autenticación Bearer y renovación del token.
- `src/stores/`: sesión y datos cargados desde la API.

## Ejecutar en Windows

1. Descarga y extrae este ZIP.
2. En Visual Studio Code, abre la carpeta que contiene directamente `package.json`.
3. En la terminal, ejecuta:

```powershell
npm install
npm run dev
```

Vite mostrará la dirección local, normalmente `http://localhost:5173`.

Si quieres comprobar que compila:

```powershell
npm run build
```

## Conectar con el backend

1. Copia `.env.example` como `.env` y configura la URL base de la API. En local el valor por defecto es:

   ```text
   VITE_API_URL=http://127.0.0.1:8000/api/v1
   ```

2. Inicia el backend FastAPI en `http://127.0.0.1:8000` y asegúrate de que su `DATABASE_URL` apunta a PostgreSQL y que ya ejecutaste `alembic upgrade head`.
3. En Render, configura `VITE_API_URL` en el servicio del frontend con la dirección pública del servicio web del backend, terminada en `/api/v1`, por ejemplo `https://mi-api.onrender.com/api/v1`. Esta variable contiene la URL de la API, no la URL ni la contraseña de PostgreSQL. Vuelve a desplegar el frontend después de cambiarla.
4. En las variables del backend, configura `CORS_ORIGINS` con el origen del frontend (sin `/api/v1` ni rutas), por ejemplo `["https://mi-frontend.onrender.com"]`. Para desarrollo local usa `["http://localhost:5173"]`. Si Vite muestra otro puerto, agrega exactamente ese origen.
5. Desde Render puedes abrir la URL de salud del backend, `https://mi-api.onrender.com/api/v1/health`; debe responder con `{"status":"ok","database":"ok"}`.

El catálogo, registro, inicio/cierre de sesión, panel administrativo, operaciones de libros/autores/categorías/socios/préstamos, usuarios y reportes consumen los endpoints del backend. Las fichas de libro incluyen una descripción opcional. Los socios solo ven el catálogo y **Mis libros**; desde cada libro disponible pueden registrar un préstamo propio, sujeto a las reglas de disponibilidad, multas, atrasos y máximo de préstamos del backend. En **Mis libros** ven los préstamos activos, atrasados, devueltos y multas. El panel requiere autenticación: los roles `admin` y `bibliotecario` pueden acceder; la gestión de usuarios solo está disponible para `admin`. El registro público crea una cuenta de socio.

Al crear un libro, se puede registrar un autor nuevo desde el mismo formulario y seleccionar una o varias categorías existentes. La portada opcional se carga automáticamente después de guardar el libro; para que Cloudinary la reciba, configura `CLOUDINARY_URL` como variable privada en el servicio backend de Render. Se aceptan imágenes JPG, PNG y WebP de hasta 5 MB.

La estructura de integración se basa en los contratos del backend:
- Roles existentes: `admin`, `bibliotecario`, `socio`.
- Libro: `titulo`, `isbn`, `anio_publicacion`, `ejemplares`, `autor_id`, `categoria_ids`.
- La respuesta de libro incluye `autor`, `categorias`, `disponibles` y `portada_url`.
- Autor: `nombre`, `nacionalidad`, `anio_naci`.
- Categoría: `nombre`, `descripcion`.
- Préstamo: `libro_id`, `socio_id`, `fecha_prestamo`, `fecha_limite`, `fecha_devolucion`, `multa`, `multa_pagada`.
- Socio: `nombre`, `email`, `telefono`, `activo`, `fecha_alta`.
- Registro público: `POST /api/v1/auth/registro`; inicio de sesión: `POST /api/v1/auth/login` con formulario OAuth2 (`username` y `password`).
- Portadas: `PUT /api/v1/libros/{id}/portada`, archivo multipart en el campo `archivo`.

No pongas contraseñas de PostgreSQL, claves privadas ni secretos de Cloudinary en el frontend. `VITE_API_URL` es pública; nunca debe contener credenciales.
