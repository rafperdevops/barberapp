# app/routes/appointments.py
# Define los endpoints CRUD para la entidad Appointment.
# Se usa un router separado para mantener el backend modular y claro.
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from datetime import date
from typing import Optional

from app.models import Appointment, AppointmentCreate, AppointmentUpdate
from app.database import get_session

router = APIRouter(prefix="/api/appointments", tags=["appointments"])


# ── CREATE ────────────────────────────────────────────────────────────────────
@router.post("", response_model=Appointment, status_code=201)
def create_appointment(
    data: AppointmentCreate,
    session: Session = Depends(get_session),
):
    """
    Registrar una nueva cita en la barbería.

    Parameters:
        data (AppointmentCreate): datos de la cita a crear.
        session (Session): sesión de base de datos.
    """
    appt = Appointment(**data.model_dump())
    session.add(appt)
    session.commit()
    session.refresh(appt)
    return appt


# ── READ ALL ──────────────────────────────────────────────────────────────────
@router.get("", response_model=list[Appointment])
def list_appointments(
    fecha:   Optional[date] = Query(None, description="Filtrar por fecha YYYY-MM-DD"),
    barbero: Optional[str]  = Query(None, description="Filtrar por nombre del barbero"),
    estado:  Optional[str]  = Query(None, description="Filtrar por estado"),
    session: Session = Depends(get_session),
):
    """
    Listar citas con filtros opcionales.

    Parameters:
        fecha (Optional[date]): fecha a filtrar en formato YYYY-MM-DD.
        barbero (Optional[str]): nombre del barbero a filtrar.
        estado (Optional[str]): estado de la cita a filtrar.
        session (Session): sesión de base de datos.
    """
    query = select(Appointment)
    if fecha:   query = query.where(Appointment.fecha   == fecha)
    if barbero: query = query.where(Appointment.barbero == barbero)
    if estado:  query = query.where(Appointment.estado  == estado)
    return session.exec(query.order_by(Appointment.fecha, Appointment.hora)).all()


# ── TODAY ─────────────────────────────────────────────────────────────────────
@router.get("/today", response_model=list[Appointment])
def today_appointments(session: Session = Depends(get_session)):
    """
    Citas del día de hoy, ordenadas por hora.

    Parameters:
        session (Session): sesión de base de datos.
    """
    query = (
        select(Appointment)
        .where(Appointment.fecha == date.today())
        .order_by(Appointment.hora)
    )
    return session.exec(query).all()


# ── READ ONE ──────────────────────────────────────────────────────────────────
@router.get("/{appt_id}", response_model=Appointment)
def get_appointment(appt_id: int, session: Session = Depends(get_session)):
    """Obtener el detalle de una cita por ID."""
    appt = session.get(Appointment, appt_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    return appt


# ── UPDATE ────────────────────────────────────────────────────────────────────
@router.put("/{appt_id}", response_model=Appointment)
def update_appointment(
    appt_id: int,
    data: AppointmentUpdate,
    session: Session = Depends(get_session),
):
    """Actualizar campos de una cita (solo los campos enviados se modifican)."""
    appt = session.get(Appointment, appt_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(appt, field, value)
    session.add(appt)
    session.commit()
    session.refresh(appt)
    return appt


# ── DELETE ────────────────────────────────────────────────────────────────────
@router.delete("/{appt_id}")
def delete_appointment(appt_id: int, session: Session = Depends(get_session)):
    """Eliminar una cita por ID."""
    appt = session.get(Appointment, appt_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    session.delete(appt)
    session.commit()
    return {"message": "Cita eliminada correctamente"}
