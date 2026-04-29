from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from db import get_db
from services.auth_service import get_current_user
from services.bitacora_service import BitacoraService
from repositories.bitacora_repository import BitacoraRepository
from schemas.bitacora import BitacoraResponse

router = APIRouter(prefix="/bitacora", tags=["Bitácora / Auditoría"])
service = BitacoraService(BitacoraRepository())

@router.get("/", response_model=List[BitacoraResponse])
def get_all(skip: int = 0, limit: int = 50, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_all(db, skip, limit, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/entidad/{tipo}/{id}", response_model=List[BitacoraResponse])
def get_by_entidad(tipo: str, id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_historial_entidad(db, tipo, id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/usuario/{usuario_id}", response_model=List[BitacoraResponse])
def get_by_usuario(usuario_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_historial_usuario(db, usuario_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
