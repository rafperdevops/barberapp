# BarberApp ✂️

Sistema de gestión de citas para barbería. Proyecto didáctico para aprender desarrollo web con Python/FastAPI, SQLite y Docker.

## Stack

- **Backend:** Python 3.12 + FastAPI + SQLModel
- **Base de datos:** SQLite (archivo `data/barberapp.db`)
- **Frontend:** HTML + CSS + JavaScript (Fetch API)
- **Contenedor:** Docker + docker-compose

---

## Correr localmente (sin Docker)

```bash
# 1. Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Crear carpeta para la base de datos
mkdir -p data

# 4. Iniciar el servidor
uvicorn app.main:app --reload --port 8000
```

Abrir en el navegador:
- `http://localhost:8000` → Frontend
- `http://localhost:8000/docs` → Swagger UI (prueba el API aquí)
- `http://localhost:8000/health` → Health check

---

## Correr con Docker

```bash
# Construir la imagen
docker build -t barberapp .

# Ejecutar con docker-compose (recomendado)
docker compose up -d

# Ver logs
docker logs -f barberapp

# Detener
docker compose down
```

---

## API REST

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/appointments` | Crear nueva cita |
| GET | `/api/appointments` | Listar citas (con filtros opcionales) |
| GET | `/api/appointments/today` | Citas del día de hoy |
| GET | `/api/appointments/{id}` | Detalle de una cita |
| PUT | `/api/appointments/{id}` | Actualizar cita |
| DELETE | `/api/appointments/{id}` | Eliminar cita |

### Filtros disponibles en GET /api/appointments

- `?fecha=2026-05-25`
- `?barbero=Don Pedro`
- `?estado=pendiente`

### Ejemplo: crear una cita

```bash
curl -X POST http://localhost:8000/api/appointments \
  -H "Content-Type: application/json" \
  -d '{
    "cliente_nombre": "Carlos Mendez",
    "cliente_telefono": "555-1234",
    "barbero": "Don Pedro",
    "servicio": "Corte + barba",
    "fecha": "2026-05-25",
    "hora": "10:30",
    "notas": "Le gusta el filo marcado"
  }'
```

---

## Estructura del proyecto

```
barberapp/
├── app/
│   ├── main.py          # Punto de entrada FastAPI
│   ├── database.py      # Conexión SQLite + SQLModel
│   ├── models.py        # Modelos de datos (Pydantic/SQLModel)
│   └── routes/
│       └── appointments.py  # Endpoints CRUD
├── public/
│   └── index.html       # Frontend single-page
├── data/                # Base de datos SQLite (generada al correr)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .dockerignore
```

---

## Despliegue en AWS Lightsail

```bash
# En el servidor (Ubuntu 22.04):
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu
# (cerrar sesión y volver a entrar)

git clone https://github.com/tu-usuario/barberapp.git
cd barberapp
mkdir -p data
docker compose up -d --build

# Abrir puerto 8000 en el firewall de Lightsail (pestaña Networking)
# Acceder en: http://TU_IP_PUBLICA:8000
```
