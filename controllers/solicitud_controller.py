from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from schemas.solicitud import SolicitudCreate, SolicitudResponse, SolicitudUpdate
from services.solicitud_service import SolicitudService
from repositories.solicitud_repository import SolicitudRepository
from services.auth_service import get_current_user, require_permissions
from services.websocket_manager import manager
from db import get_db
from typing import Optional

solicitud_controller = APIRouter()

def get_solicitud_service():
    return SolicitudService(SolicitudRepository())

@solicitud_controller.get("/", response_model=list[SolicitudResponse], dependencies=[Depends(require_permissions(["ver_solicitud"]))])
def get_solicitudes(estado: Optional[str] = None, db: Session = Depends(get_db), svc: SolicitudService = Depends(get_solicitud_service), current_user=Depends(get_current_user)):
    return svc.get_solicitudes(db, current_user, estado=estado)

@solicitud_controller.get("/{solicitud_id}", response_model=SolicitudResponse, dependencies=[Depends(require_permissions(["ver_solicitud"]))])
def get_solicitud(solicitud_id: int, db: Session = Depends(get_db), svc: SolicitudService = Depends(get_solicitud_service), current_user=Depends(get_current_user)):
    try:
        return svc.get_solicitud(db, solicitud_id, current_user)
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@solicitud_controller.post("/", response_model=SolicitudResponse, dependencies=[Depends(require_permissions(["crear_solicitud"]))])
def create_solicitud(
    data: SolicitudCreate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db), 
    svc: SolicitudService = Depends(get_solicitud_service), 
    current_user=Depends(get_current_user)
):
    try:
        sol_db = svc.create_solicitud(db, data, current_user)
        
        # Broadcast vía WebSocket (en segundo plano para no bloquear)
        payload = {
            "tipo": "nueva_solicitud",
            "solicitud_id": sol_db.id,
            "sucursal_id": sol_db.sucursal_id,
            "estado": sol_db.estado,
            "descripcion": sol_db.descripcion,
            "cliente_id": sol_db.cliente_id,
            "vehiculo_id": sol_db.vehiculo_id,
            "servicio_sucursal_id": sol_db.servicio_sucursal_id
        }
        background_tasks.add_task(manager.broadcast_to_sucursal, sol_db.sucursal_id, payload)
        
        return sol_db
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@solicitud_controller.patch("/{solicitud_id}/estado", response_model=SolicitudResponse, dependencies=[Depends(require_permissions(["actualizar_estado_servicio"]))])
def actualizar_estado(
    solicitud_id: int, 
    data: SolicitudUpdate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db), 
    svc: SolicitudService = Depends(get_solicitud_service), 
    current_user=Depends(get_current_user)
):
    try:
        sol = svc.actualizar_estado(db, solicitud_id, data, current_user)
        
        # Notificar cambio de estado en la sala de la solicitud
        payload = {
            "tipo": "estado_actualizado",
            "solicitud_id": sol.id,
            "estado": sol.estado
        }
        background_tasks.add_task(manager.broadcast_to_solicitud, sol.id, payload)
        
        return sol
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@solicitud_controller.patch("/{solicitud_id}/decidir", response_model=SolicitudResponse, dependencies=[Depends(require_permissions(["decidir_solicitud"]))])
def decidir_solicitud(
    solicitud_id: int, 
    data: SolicitudUpdate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db), 
    svc: SolicitudService = Depends(get_solicitud_service), 
    current_user=Depends(get_current_user)
):
    try:
        sol = svc.actualizar_estado(db, solicitud_id, data, current_user)
        
        # Notificar decisión (aceptada/rechazada)
        payload = {
            "tipo": "estado_actualizado",
            "solicitud_id": sol.id,
            "estado": sol.estado
        }
        background_tasks.add_task(manager.broadcast_to_solicitud, sol.id, payload)
        
        return sol
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@solicitud_controller.patch("/{solicitud_id}/cancelar", response_model=SolicitudResponse, dependencies=[Depends(require_permissions(["cancelar_solicitud"]))])
def cancelar_solicitud(
    solicitud_id: int, 
    background_tasks: BackgroundTasks,
    motivo: Optional[str] = None, 
    db: Session = Depends(get_db), 
    svc: SolicitudService = Depends(get_solicitud_service), 
    current_user=Depends(get_current_user)
):
    try:
        sol = svc.cancelar_solicitud(db, solicitud_id, motivo or "", current_user)
        
        # Notificar cancelación
        payload = {
            "tipo": "estado_actualizado",
            "solicitud_id": sol.id,
            "estado": "cancelada",
            "motivo": motivo
        }
        background_tasks.add_task(manager.broadcast_to_solicitud, sol.id, payload)
        
        return sol
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
