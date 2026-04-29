from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from db import get_db
from services.auth_service import get_current_user
from services.turno_tecnico_service import TurnoTecnicoService
from repositories.turno_tecnico_repository import TurnoTecnicoRepository
from schemas.turno_tecnico import TurnoTecnicoCreate, TurnoTecnicoUpdate, TurnoTecnicoResponse

router = APIRouter(prefix="/turnos-tecnico", tags=["Turnos Técnico"])
service = TurnoTecnicoService(TurnoTecnicoRepository())

@router.get("/tecnico/{tecnico_id}", response_model=List[TurnoTecnicoResponse])
def get_turnos_by_tecnico(tecnico_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_by_tecnico(db, tecnico_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/sucursal/{sucursal_id}", response_model=List[TurnoTecnicoResponse])
def get_turnos_by_sucursal(sucursal_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_by_sucursal(db, sucursal_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/", response_model=TurnoTecnicoResponse)
def create_turno(data: TurnoTecnicoCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.create(db, data, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{turno_id}", response_model=TurnoTecnicoResponse)
def update_turno(turno_id: int, data: TurnoTecnicoUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.update(db, turno_id, data, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{turno_id}", response_model=TurnoTecnicoResponse)
def delete_turno(turno_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.desactivar(db, turno_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
