# app/models.py
# Contiene los modelos de datos de la aplicación, tanto para la base de datos como para la validación de entradas.
from sqlmodel import Field, SQLModel
from enum import Enum
from typing import Optional
from datetime import date


class ServicioEnum(str, Enum):
    corte       = "Corte clásico"
    corte_barba = "Corte + barba"
    barba       = "Diseño de barba"
    afeitado    = "Afeitado tradicional"
    infantil    = "Corte infantil"


class EstadoEnum(str, Enum):
    pendiente  = "pendiente"
    confirmada = "confirmada"
    cancelada  = "cancelada"


# Un solo modelo sirve como tabla SQLite y como schema de validación REST
class Appointment(SQLModel, table=True):
    id:               Optional[int]  = Field(default=None, primary_key=True)
    cliente_nombre:   str
    cliente_telefono: str
    barbero:          str
    servicio:         ServicioEnum
    fecha:            date
    hora:             str            # "10:30"
    estado:           EstadoEnum     = Field(default=EstadoEnum.pendiente)
    notas:            Optional[str]  = None


# Schema para crear (sin id ni estado — se asignan automáticamente)
class AppointmentCreate(SQLModel):
    cliente_nombre:   str
    cliente_telefono: str
    barbero:          str
    servicio:         ServicioEnum
    fecha:            date
    hora:             str
    notas:            Optional[str] = None


# Schema para actualizar (todos los campos opcionales → PATCH semántico)
class AppointmentUpdate(SQLModel):
    cliente_nombre:   Optional[str]          = None
    cliente_telefono: Optional[str]          = None
    barbero:          Optional[str]          = None
    servicio:         Optional[ServicioEnum] = None
    fecha:            Optional[date]         = None
    hora:             Optional[str]          = None
    estado:           Optional[EstadoEnum]   = None
    notas:            Optional[str]          = None
