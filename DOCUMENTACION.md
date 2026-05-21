# Documentación del proyecto BarberApp

Este documento explica el propósito y funcionamiento de cada archivo del proyecto. Está organizado por archivo y sección, con detalles de cada línea o bloque de líneas.

---

## Dockerfile

1. `FROM python:3.12-slim`
   - Base ligera de Python 3.12 sobre Debian para construir la imagen.
2. `WORKDIR /app`
   - Establece `/app` como directorio de trabajo dentro del contenedor.
3. `ENV PYTHONDONTWRITEBYTECODE=1 \`
4. `    PYTHONUNBUFFERED=1 \`
5. `    DB_PATH=/app/data/barberapp.db`
   - Define variables de entorno:
     - `PYTHONDONTWRITEBYTECODE=1`: evita la creación de archivos `.pyc`.
     - `PYTHONUNBUFFERED=1`: fuerza salida no bufferizada para ver logs en tiempo real.
     - `DB_PATH=/app/data/barberapp.db`: ruta de la base de datos SQLite.
6. `COPY requirements.txt .`
   - Copia el archivo de dependencias al contenedor.
7. `RUN pip install --no-cache-dir -r requirements.txt`
   - Instala las dependencias listadas sin cache local.
8. `COPY . .`
   - Copia todo el código del proyecto al contenedor.
9. `RUN mkdir -p /app/data`
   - Crea el directorio `data` dentro del contenedor.
10. `EXPOSE 8000`
    - Declara el puerto 8000 como puerto expuesto por el contenedor.
11. `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`
    - Inicia la aplicación FastAPI con Uvicorn en todas las interfaces.

---

## docker-compose.yml

1. `version: '3.9'`
   - Define la versión del formato de Compose.
3. `services:`
   - Inicia la configuración de servicios.
4. `  barberapp:`
   - Define el servicio principal `barberapp`.
5. `    build: .`
   - Construye la imagen desde el Dockerfile en el directorio actual.
6. `    container_name: barberapp`
   - Nombra el contenedor `barberapp`.
7. `    ports:`
   - Expone puertos del contenedor al host.
8. `      - "8000:8000"`
   - Mapea el puerto 8000 del host al puerto 8000 del contenedor.
9. `    volumes:`
   - Define volúmenes persistentes.
10. `      - "./data:/app/data"`
    - Persiste la base de datos SQLite en el host.
11. `    environment:`
    - Variables de entorno para el contenedor.
12. `      - DB_PATH=/app/data/barberapp.db`
    - Ruta interna de la base de datos.
13. `    restart: unless-stopped`
    - Reinicia el contenedor automáticamente excepto si se detiene manualmente.

---

## requirements.txt

1. `fastapi==0.111.0`
   - Framework web moderno usado para la API.
2. `uvicorn[standard]==0.29.0`
   - Servidor ASGI para ejecutar FastAPI.
3. `sqlmodel==0.0.18`
   - Librería ORM + validación de modelos basada en SQLAlchemy y Pydantic.
4. `python-multipart==0.0.9`
   - Soporte para formularios multipart, útil si se extiende la app.

---

## app/__init__.py

- Archivo vacío. Se usa para marcar `app` como paquete Python.

---

## app/database.py

1. `from sqlmodel import SQLModel, create_engine, Session`
   - Importa SQLModel para definir modelos y crear la conexión.
2. `import os`
   - Importa el módulo para leer variables de entorno y rutas.

4. `DB_PATH = os.getenv("DB_PATH", "data/barberapp.db")`
   - Toma la ruta de la base de datos desde `DB_PATH`, o usa `data/barberapp.db` por defecto.
5. `DATABASE_URL = f"sqlite:///{DB_PATH}"`
   - Construye la URL de conexión SQLite.

8. `engine = create_engine(`
9. `    DATABASE_URL,`
10. `    connect_args={"check_same_thread": False},`
11. `    echo=False,  # cambiar a True para ver el SQL generado durante desarrollo`
12. `)`
   - Crea el motor de base de datos SQLite.
   - `check_same_thread=False` permite conexiones compartidas entre hilos de FastAPI.
   - `echo=False` evita imprimir SQL en consola; se puede activar en desarrollo.

15. `def create_db():`
16. `    """Crea todas las tablas si no existen. Se llama al iniciar la app."""`
17. `    os.makedirs(os.path.dirname(DB_PATH) if os.path.dirname(DB_PATH) else "data", exist_ok=True)`
18. `    SQLModel.metadata.create_all(engine)`
   - Crea el directorio de la base de datos si no existe.
   - Genera todas las tablas definidas en los modelos.

21. `def get_session():`
22. `    """Dependency injection de FastAPI — una sesión por request."""`
23. `    with Session(engine) as session:`
24. `        yield session`
   - Genera una sesión de base de datos para cada petición.
   - Permite usar `Depends(get_session)` en los endpoints.

---

## app/main.py

1. `from fastapi import FastAPI`
   - Importa la clase principal de FastAPI.
2. `from fastapi.staticfiles import StaticFiles`
   - Permite servir archivos estáticos.
3. `from fastapi.responses import FileResponse`
   - Envía archivos como respuesta HTTP.
4. `from contextlib import asynccontextmanager`
   - Crea un gestor de contexto asíncrono para el ciclo de vida.
5. `import os`
   - Importa funciones para trabajar con el sistema de archivos.

7. `from app.database import create_db`
   - Importa la función para crear la base de datos al iniciar.
8. `from app.routes.appointments import router as appointments_router`
   - Importa el router con los endpoints de citas.

11. `@asynccontextmanager`
12. `async def lifespan(app: FastAPI):`
13. `    create_db()`
14. `    yield`
   - Define el ciclo de vida de la app.
   - Ejecuta `create_db()` una vez antes de arrancar.

17. `app = FastAPI(`
18. `    title="BarberApp",`
19. `    description="Sistema de gestión de citas para barbería",`
20. `    version="1.0.0",`
21. `    lifespan=lifespan,`
22. `    redirect_slashes=False,`
23. `)`
   - Crea la aplicación FastAPI con metadatos.
   - `redirect_slashes=False` evita redirecciones automáticas de rutas con/sin slash.

25. `app.include_router(appointments_router)`
   - Registra el router de citas en la aplicación.

27. `if os.path.exists("public"):`
28. `    app.mount("/static", StaticFiles(directory="public"), name="static")`
   - Si existe la carpeta `public`, la sirve desde `/static`.

31. `@app.get("/", include_in_schema=False)`
32. `def root():`
33. `    return FileResponse("public/index.html")`
   - Sirve el frontend principal en la ruta raíz.
   - `include_in_schema=False` oculta esta ruta de la documentación Swagger.

36. `@app.get("/health", tags=["system"])`
37. `def health():`
38. `    """Health check — verifica que el servidor responde correctamente."""`
39. `    from datetime import datetime`
40. `    return {"status": "ok", "timestamp": datetime.now().isoformat()}`
   - Endpoint de salud que devuelve `status` y timestamp.

---

## app/models.py

1. `from sqlmodel import Field, SQLModel`
   - Importa la base para definir modelos y campos.
2. `from enum import Enum`
   - Importa clase base para enumerados.
3. `from typing import Optional`
   - Permite campos opcionales.
4. `from datetime import date`
   - Usa `date` para fechas de cita.

7. `class ServicioEnum(str, Enum):`
   - Define los tipos de servicio permitidos.
8-13. `    ...`
   - Valores: `corte`, `corte_barba`, `barba`, `afeitado`, `infantil`.

16. `class EstadoEnum(str, Enum):`
   - Define los estados posibles de una cita.
17-19. `    ...`
   - Valores: `pendiente`, `confirmada`, `cancelada`.

23. `class Appointment(SQLModel, table=True):`
   - Modelo principal que actúa como tabla SQLite y schema API.
24. `    id:               Optional[int]  = Field(default=None, primary_key=True)`
   - Identificador auto incremental.
25. `    cliente_nombre:   str`
   - Nombre del cliente.
26. `    cliente_telefono: str`
   - Teléfono del cliente.
27. `    barbero:          str`
   - Nombre del barbero asignado.
28. `    servicio:         ServicioEnum`
   - Servicio seleccionado.
29. `    fecha:            date`
   - Fecha de la cita.
30. `    hora:             str            # "10:30"`
   - Hora de la cita en formato string.
31. `    estado:           EstadoEnum     = Field(default=EstadoEnum.pendiente)`
   - Estado de la cita por defecto `pendiente`.
32. `    notas:            Optional[str]  = None`
   - Notas adicionales del cliente.

36. `class AppointmentCreate(SQLModel):`
   - Modelo para crear citas.
   - No incluye `id` ni `estado`, se asignan automáticamente.
37-44. `    ...`
   - Campos obligatorios y opcionales necesarios para crear la cita.

48. `class AppointmentUpdate(SQLModel):`
   - Modelo para actualizar citas.
   - Todos sus campos son opcionales para permitir actualizaciones parciales.
49-57. `    ...`
   - Campos opcionales: `cliente_nombre`, `cliente_telefono`, `barbero`, `servicio`, `fecha`, `hora`, `estado`, `notas`.

---

## app/routes/appointments.py

1. `from fastapi import APIRouter, Depends, HTTPException, Query`
   - Importa las herramientas de FastAPI para rutas, dependencias, errores y query params.
2. `from sqlmodel import Session, select`
   - Importa la sesión y el constructor de consultas.
3. `from datetime import date`
   - Para obtener la fecha actual.
4. `from typing import Optional`
   - Para parámetros opcionales.

6. `from app.models import Appointment, AppointmentCreate, AppointmentUpdate`
   - Importa modelos de datos.
7. `from app.database import get_session`
   - Importa la dependencia que entrega sesiones de BD.

9. `router = APIRouter(prefix="/api/appointments", tags=["appointments"])`
   - Crea un router con prefijo común para la API de citas.

12. `@router.post("", response_model=Appointment, status_code=201)`
13. `def create_appointment(...):`
   - Endpoint para crear una nueva cita.
14-16. `    ...`
   - Recibe datos validados, guarda el registro y devuelve la cita creada.

22. `@router.get("", response_model=list[Appointment])`
23. `def list_appointments(...):`
   - Endpoint para listar citas con filtros opcionales.
24-27. `    ...`
   - `fecha`, `barbero`, `estado` son parámetros query.
29. `    query = select(Appointment)`
   - Construye la consulta base.
30-32. `    if ... query = query.where(...)`
   - Aplica filtros si se envían.
33. `    return session.exec(query.order_by(Appointment.fecha, Appointment.hora)).all()`
   - Ordena por fecha y hora y devuelve la lista.

38. `@router.get("/today", response_model=list[Appointment])`
39. `def today_appointments(session: Session = Depends(get_session)):`
   - Endpoint para citas del día actual.
41-44. `    query = ...` y `return ...`
   - Filtra por `date.today()` y ordena por hora.

49. `@router.get("/{appt_id}", response_model=Appointment)`
50. `def get_appointment(appt_id: int, session: Session = Depends(get_session)):`
   - Endpoint para obtener una cita por su ID.
52. `    appt = session.get(Appointment, appt_id)`
53-54. `    if not appt: raise HTTPException(...)`
   - Devuelve 404 si no existe.
55. `    return appt`

59. `@router.put("/{appt_id}", response_model=Appointment)`
60. `def update_appointment(...):`
   - Endpoint para actualizar una cita.
63. `    appt = session.get(Appointment, appt_id)`
64-65. `    if not appt: raise HTTPException(...)`
66-67. `    for field, value in data.model_dump(exclude_unset=True).items():`
68. `        setattr(appt, field, value)`
   - Aplica solo los campos enviados en el request.
69-71. `    session.add(appt); session.commit(); session.refresh(appt)`
   - Guarda y refresca el objeto.
72. `    return appt`

76. `@router.delete("/{appt_id}")`
77. `def delete_appointment(appt_id: int, session: Session = Depends(get_session)):`
   - Endpoint para eliminar una cita.
79-82. `    appt = session.get(...); if not appt: raise HTTPException(...)`
83-84. `    session.delete(appt); session.commit()`
85. `    return {"message": "Cita eliminada correctamente"}`

---

## public/index.html

### Metadatos y estilos

- `<!DOCTYPE html>`: declara HTML5.
- `<html lang="es">`: documento en español.
- `<meta charset="UTF-8" />`: codificación UTF-8.
- `<meta name="viewport" content="width=device-width, initial-scale=1.0" />`: diseño móvil responsivo.
- `<title>BarberApp</title>`: título de la pestaña.
- `<style> ... </style>`: estilos CSS integrados para la interfaz.
  - Define variables CSS de tema oscuro.
  - Estiliza header, formulario, tarjetas, botones, pestañas, listado de citas, filtros, banners de estado y mensajes toast.
  - Incluye reglas responsivas para pantallas pequeñas.

### Estructura HTML principal

- `<header>`: barra superior con logo y fecha actual.
- `<main>`: contenedor principal con dos columnas:
  - panel izquierdo: formulario de nueva cita.
  - panel derecho: lista de citas y filtros.
- El formulario usa campos para cliente, teléfono, barbero, servicio, fecha, hora, estado y notas.
- El panel derecho tiene pestañas `Hoy` y `Todas`.
  - `Hoy` muestra estadísticas y citas del día.
  - `Todas` permite filtrar por fecha, barbero y estado.
- Mensaje toast `#toast` para mostrar alertas temporales.

### Script JavaScript

1. `const API = '/api/appointments';`
   - Ruta base para la API de citas.

2. `document.addEventListener('DOMContentLoaded', () => { ... });`
   - Inicializa la página al cargar.
   - Muestra la fecha actual en el header.
   - Pone el campo `fecha` con la fecha de hoy.
   - Carga las citas de hoy.

3. Variable `activeTab` y función `switchTab(tab, el)`:
   - Administra el cambio entre pestañas `Hoy` y `Todas`.
   - Activa el panel correspondiente y recarga datos.

4. `async function loadToday()`:
   - Consulta `GET /api/appointments/today`.
   - Renderiza estadísticas y tarjetas de citas de hoy.
   - Muestra mensaje de error si falla la carga.

5. `function renderStats(data)`:
   - Actualiza contadores de total, pendientes y confirmadas.

6. `async function loadAll()`:
   - Consulta `GET /api/appointments` con filtros.
   - Filtra por fecha, barbero y estado si existen.
   - Muestra el listado de todas las citas.

7. `function renderCard(a)`:
   - Genera el HTML de cada tarjeta de cita.
   - Incluye hora, estado, cliente, servicio, barbero, fecha, notas y teléfono.
   - Añade botones para confirmar, editar y eliminar.

8. `function esc(s)`:
   - Escapa texto para prevenir inyección HTML.

9. `async function submitForm(e)`:
   - Maneja envío del formulario.
   - Crea o actualiza cita según si hay `edit-id`.
   - Usa `POST` o `PUT` a la API.
   - Muestra mensaje de éxito o error.

10. `async function editAppt(id)`:
    - Carga los datos de una cita existente.
    - Completa el formulario para edición.
    - Muestra controles de edición y estado.

11. `async function quickConfirm(id)`:
    - Cambia el estado de la cita a `confirmada`.
    - Llama al endpoint `PUT /api/appointments/{id}` con `{estado:'confirmada'}`.

12. `async function deleteAppt(id)`:
    - Confirma con el usuario antes de eliminar.
    - Llama a `DELETE /api/appointments/{id}`.

13. `function resetForm()`:
    - Limpia el formulario y restaura su estado para nueva cita.

14. `function refresh()`:
    - Recarga los datos según la pestaña activa.

15. `function toast(msg, type)`:
    - Muestra un mensaje breve en la esquina inferior derecha.
    - Limpia el temporizador anterior y oculta el toast después de 2.8 segundos.

---

## Resumen de flujo general

1. Al iniciar la app, `app.main` crea la base de datos SQLite si no existe.
2. `app.main` monta el router de citas y sirve el frontend desde `public/index.html`.
3. `app.database` administra la conexión SQLite y provee sesiones a cada petición.
4. `app.models` define los modelos y esquemas de datos usados en la API.
5. `app.routes.appointments` expone endpoints CRUD para gestionar citas.
6. El frontend consume esos endpoints para crear, editar, confirmar y eliminar citas.
7. `Dockerfile` y `docker-compose.yml` permiten ejecutar la aplicación en contenedor.
8. `requirements.txt` lista las dependencias necesarias para instalar el proyecto.

---

## Cómo usar esta documentación

- Usa `Dockerfile` y `docker-compose.yml` para desplegar en contenedores.
- Lee `app/main.py`, `app/database.py`, `app/models.py` y `app/routes/appointments.py` para entender el backend.
- Consulta `public/index.html` para ver la interfaz y la lógica de cliente.
- El archivo `README.md` ya describe cómo instalar y ejecutar el proyecto.
