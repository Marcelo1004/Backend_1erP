from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from db import get_db
from services.auth_service import get_current_user
from services.especialidad_tecnico_service import EspecialidadTecnicoService
from repositories.especialidad_tecnico_repository import EspecialidadTecnicoRepository
from schemas.especialidad_tecnico import EspecialidadTecnicoCreate, EspecialidadTecnicoUpdate, EspecialidadTecnicoResponse

router = APIRouter(prefix="/especialidades-tecnico", tags=["Especialidades Técnico"])
service = EspecialidadTecnicoService(EspecialidadTecnicoRepository())

@router.get("/{tecnico_id}", response_model=List[EspecialidadTecnicoResponse])
def get_especialidades(tecnico_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_by_tecnico(db, tecnico_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/", response_model=EspecialidadTecnicoResponse)
def create_especialidad(data: EspecialidadTecnicoCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.create(db, data, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{esp_id}", response_model=EspecialidadTecnicoResponse)
def update_especialidad(esp_id: int, data: EspecialidadTecnicoUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.update(db, esp_id, data, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{esp_id}", response_model=EspecialidadTecnicoResponse)
def delete_especialidad(esp_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.desactivar(db, esp_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
