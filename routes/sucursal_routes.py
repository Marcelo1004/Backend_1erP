from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Any
from db import get_db
from services.auth_service import get_current_user
from controllers.sucursal_controller import sucursal_controller

sucursal_router = APIRouter()

@sucursal_router.get("/sucursales/para-clientes", response_model=List[Any], tags=["sucursales"])
def get_sucursales_disponibles_route(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """
    Retorna sucursales activas con servicios disponibles.
    Accesible para cualquier usuario autenticado sin permisos RBAC adicionales.
    """
    from models.sucursal import Sucursal
    from models.servicio_sucursal import ServicioSucursal

    sucursales = db.query(Sucursal).filter(Sucursal.status == "activo").all()
    result = []
    for s in sucursales:
        servicios = db.query(ServicioSucursal).filter(
            ServicioSucursal.sucursal_id == s.id,
            ServicioSucursal.disponible == True
        ).all()
        if servicios:
            result.append({
                "id": s.id,
                "nombre": s.nombre,
                "direccion": s.direccion,
                "latitud": s.latitud,
                "longitud": s.longitud,
                "servicios_sucursales": [
                    {"id": ss.id, "servicio_id": ss.servicio_id, "precio_local": ss.precio_local}
                    for ss in servicios
                ]
            })
    return result

sucursal_router.include_router(sucursal_controller, prefix="/sucursales", tags=["sucursales"])
