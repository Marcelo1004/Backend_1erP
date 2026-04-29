from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Any
from db import get_db
from services.auth_service import get_current_user
from services.despacho_service import DespachoService
from schemas.asignacion import AsignacionResponse

router = APIRouter(prefix="/despacho", tags=["Despacho Inteligente"])
service = DespachoService()

@router.get("/{solicitud_id}/sugerencias", response_model=List[Any])
def get_sugerencias(solicitud_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.sugerir_tecnicos(db, solicitud_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{solicitud_id}/confirmar/{tecnico_id}", response_model=AsignacionResponse)
def confirmar_asignacion(solicitud_id: int, tecnico_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.confirmar_asignacion(db, solicitud_id, tecnico_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
