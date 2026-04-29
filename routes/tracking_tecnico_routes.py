from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from db import get_db
from services.auth_service import get_current_user
from services.tracking_tecnico_service import TrackingTecnicoService
from repositories.tracking_tecnico_repository import TrackingTecnicoRepository
from schemas.tracking_tecnico import TrackingTecnicoCreate, TrackingTecnicoResponse, UltimaUbicacionResponse
from services.websocket_manager import manager

router = APIRouter(prefix="/tracking", tags=["Tracking Técnico"])
service = TrackingTecnicoService(TrackingTecnicoRepository())

@router.post("/", response_model=TrackingTecnicoResponse)
def reportar_ubicacion(
    data: TrackingTecnicoCreate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_user)
):
    try:
        tracking = service.reportar_ubicacion(db, data, current_user)
        
        # Emitir ubicación en tiempo real a la sala de la solicitud
        payload = {
            "tipo": "ubicacion_tecnico",
            "solicitud_id": tracking.solicitud_id,
            "tecnico_id": tracking.tecnico_id,
            "latitud": tracking.latitud,
            "longitud": tracking.longitud,
            "timestamp": tracking.fecha_registro
        }
        background_tasks.add_task(manager.broadcast_to_solicitud, tracking.solicitud_id, payload)
        
        return tracking
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{solicitud_id}", response_model=List[TrackingTecnicoResponse])
def get_historial(solicitud_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_historial(db, solicitud_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{solicitud_id}/ultima", response_model=UltimaUbicacionResponse)
def get_ultima_ubicacion(solicitud_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    try:
        return service.get_ultima_ubicacion(db, solicitud_id, current_user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
