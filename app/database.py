# app/database.py
# Configura la conexión SQLite y provee la sesión de base de datos para la aplicación.
from sqlmodel import SQLModel, create_engine, Session
import os

# La ruta viene de una variable de entorno → fácil de cambiar en Docker
DB_PATH = os.getenv("DB_PATH", "data/barberapp.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

# check_same_thread=False es obligatorio para FastAPI (requests concurrentes)
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,  # cambiar a True para ver el SQL generado durante desarrollo
)


def create_db():
    """
    Crea todas las tablas si no existen.

    No recibe parámetros.
    """
    os.makedirs(os.path.dirname(DB_PATH) if os.path.dirname(DB_PATH) else "data", exist_ok=True)
    SQLModel.metadata.create_all(engine)


def get_session():
    """
    Genera una sesión de base de datos por request.

    Returns:
        Generator[Session, None, None]: sesión de SQLModel.
    """
    with Session(engine) as session:
        yield session
