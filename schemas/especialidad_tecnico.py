from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EspecialidadTecnicoBase(BaseModel):
    tecnico_id: int
    nombre: str
    descripcion: Optional[str] = None
    activo: bool = True


class EspecialidadTecnicoCreate(EspecialidadTecnicoBase):
    pass


class EspecialidadTecnicoUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    activo: Optional[bool] = None


class EspecialidadTecnicoResponse(EspecialidadTecnicoBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
