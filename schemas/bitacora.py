from pydantic import BaseModel
from typing import Optional, Any, Dict
from datetime import datetime


class BitacoraResponse(BaseModel):
    id: int
    entidad_tipo: str
    entidad_id: int
    accion: str
    descripcion: str
    usuario_id: Optional[int] = None
    metadata_extra: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True
