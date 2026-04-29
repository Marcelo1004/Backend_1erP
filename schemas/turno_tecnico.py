from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import time, datetime


class TurnoTecnicoBase(BaseModel):
    tecnico_id: int
    sucursal_id: int
    dia_semana: int         # 0=Lunes ... 6=Domingo
    hora_inicio: time
    hora_fin: time
    activo: bool = True

    @field_validator("dia_semana")
    @classmethod
    def validar_dia(cls, v):
        if v < 0 or v > 6:
            raise ValueError("dia_semana debe ser entre 0 (Lunes) y 6 (Domingo).")
        return v


class TurnoTecnicoCreate(TurnoTecnicoBase):
    pass


class TurnoTecnicoUpdate(BaseModel):
    hora_inicio: Optional[time] = None
    hora_fin: Optional[time] = None
    activo: Optional[bool] = None


class TurnoTecnicoResponse(TurnoTecnicoBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
