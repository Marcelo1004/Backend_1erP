from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TrackingTecnicoCreate(BaseModel):
    solicitud_id: int
    latitud: float
    longitud: float


class TrackingTecnicoResponse(BaseModel):
    id: int
    solicitud_id: int
    tecnico_id: int
    latitud: float
    longitud: float
    timestamp: datetime

    class Config:
        from_attributes = True


class UltimaUbicacionResponse(BaseModel):
    solicitud_id: int
    tecnico_id: int
    latitud: float
    longitud: float
    timestamp: datetime

    class Config:
        from_attributes = True
