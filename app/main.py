# app/main.py
# Punto de entrada de la aplicación FastAPI.
# Crea el servidor, monta los routers y sirve el frontend estático.
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from app.database import create_db
from app.routes.appointments import router as appointments_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Context manager del ciclo de vida de la aplicación.

    Parameters:
        app (FastAPI): instancia de la aplicación FastAPI.
    """
    create_db()
    yield


app = FastAPI(
    title="BarberApp",
    description="Sistema de gestión de citas para barbería",
    version="1.0.0",
    lifespan=lifespan,
    redirect_slashes=False,
)

app.include_router(appointments_router)

if os.path.exists("public"):
    app.mount("/static", StaticFiles(directory="public"), name="static")


@app.get("/", include_in_schema=False)
def root():
    """
    Sirve la página principal del frontend.

    No recibe parámetros.

    Returns:
        FileResponse: archivo HTML principal.
    """
    return FileResponse("public/index.html")


@app.get("/health", tags=["system"])
def health():
    """Health check — verifica que el servidor responde correctamente."""
    from datetime import datetime
    return {"status": "ok", "timestamp": datetime.now().isoformat()}
