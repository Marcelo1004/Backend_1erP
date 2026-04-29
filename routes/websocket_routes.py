from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.websocket_manager import manager

websocket_router = APIRouter()

@websocket_router.websocket("/ws/sucursal/{sucursal_id}")
async def websocket_sucursal(websocket: WebSocket, sucursal_id: int):
    """
    Sala de la sucursal para notificaciones administrativas al encargado.
    """
    await manager.connect_sucursal(websocket, sucursal_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_sucursal(websocket, sucursal_id)
    except Exception as e:
        print(f"[WS] Error en sucursal {sucursal_id}: {e}")
        manager.disconnect_sucursal(websocket, sucursal_id)

@websocket_router.websocket("/ws/solicitud/{solicitud_id}")
async def websocket_solicitud(websocket: WebSocket, solicitud_id: int):
    """
    Sala de la solicitud para seguimiento en tiempo real (Tracking/Progreso).
    """
    await manager.connect_solicitud(websocket, solicitud_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_solicitud(websocket, solicitud_id)
    except Exception as e:
        print(f"[WS] Error en solicitud {solicitud_id}: {e}")
        manager.disconnect_solicitud(websocket, solicitud_id)
