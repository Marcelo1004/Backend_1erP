import asyncio
import websockets
import requests
import json
import jwt
from datetime import datetime, timedelta

JWT_SECRET_KEY = "Fase1_Auth_Secret_No_En_Prod"
ALGORITHM = "HS256"

def create_token(user_id: str):
    expire = datetime.utcnow() + timedelta(minutes=120)
    to_encode = {"sub": user_id, "exp": expire}
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=ALGORITHM)

BASE_URL = "http://127.0.0.1:8000/api/v1"
WS_URL = "ws://127.0.0.1:8000/api/v1"

async def test_ws():
    # Token for a technician/client. Let's use user id 1
    token = create_token("1")
    headers = {"Authorization": f"Bearer {token}"}

    # Let's get valid IDs from DB directly using sqlalchemy to avoid errors
    from sqlalchemy import create_engine, text
    engine = create_engine('postgresql+psycopg2://postgres:1004@localhost:5432/veltra_db')
    with engine.connect() as conn:
        cliente_id = conn.execute(text("SELECT id FROM usuarios WHERE id = 1")).scalar() or 1
        vehiculo_id = conn.execute(text("SELECT id FROM vehiculos LIMIT 1")).scalar() or 1
        sucursal_id = conn.execute(text("SELECT id FROM sucursales LIMIT 1")).scalar() or 1
        servicio_sucursal_id = conn.execute(text("SELECT id FROM servicios_sucursales LIMIT 1")).scalar() or 1
        tecnico_id = conn.execute(text("SELECT id FROM tecnicos LIMIT 1")).scalar() or 1

    print(f"Using IDs: cliente={cliente_id}, vehiculo={vehiculo_id}, sucursal={sucursal_id}, servicio={servicio_sucursal_id}, tecnico={tecnico_id}")

    # Start WS connection to sucursal
    ws_sucursal_uri = f"{WS_URL}/ws/sucursal/{sucursal_id}"
    print(f"Connecting to {ws_sucursal_uri}...")
    
    async with websockets.connect(ws_sucursal_uri) as ws_sucursal:
        print("Connected to sucursal WS")
        
        # Make HTTP request to create solicitud
        payload = {
            "cliente_id": cliente_id,
            "vehiculo_id": vehiculo_id,
            "servicio_sucursal_id": servicio_sucursal_id,
            "sucursal_id": sucursal_id,
            "descripcion": "Problema de prueba con motor",
            "latitud": -17.7833,
            "longitud": -63.1821
        }
        
        print("Sending POST /solicitudes/...")
        r = requests.post(f"{BASE_URL}/solicitudes/", json=payload, headers=headers)
        if r.status_code != 200:
            print(f"Error creating solicitud: {r.status_code} {r.text}")
            return
            
        solicitud = r.json()
        solicitud_id = solicitud["id"]
        print(f"Solicitud created with ID {solicitud_id}")

        # Wait for WS message
        try:
            msg = await asyncio.wait_for(ws_sucursal.recv(), timeout=5.0)
            print("Received on sucursal WS:", msg)
        except asyncio.TimeoutError:
            print("Timeout waiting for message on sucursal WS")

    # Now we have a solicitud, let's create an asignacion so we can respond to it
    # First, let's see what events the solicitud WS receives
    ws_solicitud_uri = f"{WS_URL}/ws/solicitud/{solicitud_id}"
    print(f"\nConnecting to {ws_solicitud_uri}...")
    
    async with websockets.connect(ws_solicitud_uri) as ws_solicitud:
        print("Connected to solicitud WS")

        # Create asignacion (encargado assigns a technician)
        asignacion_payload = {
            "solicitud_id": solicitud_id,
            "tecnico_id": tecnico_id,
            "observacion": "Asignacion de prueba"
        }
        r = requests.post(f"{BASE_URL}/asignaciones/", json=asignacion_payload, headers=headers)
        if r.status_code != 200:
            print(f"Error creating asignacion: {r.status_code} {r.text}")
            return
        asignacion = r.json()
        asignacion_id = asignacion["id"]
        print(f"Asignacion created with ID {asignacion_id}")

        # 7. Probar eventos:
        # PATCH /asignaciones/{id}/responder
        print(f"\nSending PATCH /asignaciones/{asignacion_id}/responder (acepto=True)...")
        r = requests.patch(f"{BASE_URL}/asignaciones/{asignacion_id}/responder", params={"acepto": True}, headers=headers)
        print("Response:", r.status_code, r.text)
        try:
            msg = await asyncio.wait_for(ws_solicitud.recv(), timeout=2.0)
            print("Received on solicitud WS (responder):", msg)
        except asyncio.TimeoutError:
            print("Timeout waiting for message on solicitud WS (responder)")

        # PATCH /asignaciones/{id}/progreso
        print(f"\nSending PATCH /asignaciones/{asignacion_id}/progreso (estado=en_camino)...")
        r = requests.patch(f"{BASE_URL}/asignaciones/{asignacion_id}/progreso", params={"nuevo_estado": "en_camino"}, headers=headers)
        print("Response:", r.status_code, r.text)
        try:
            msg = await asyncio.wait_for(ws_solicitud.recv(), timeout=2.0)
            print("Received on solicitud WS (progreso):", msg)
        except asyncio.TimeoutError:
            print("Timeout waiting for message on solicitud WS (progreso)")

        # POST /tracking/
        tracking_payload = {
            "solicitud_id": solicitud_id,
            "latitud": -17.7850,
            "longitud": -63.1800,
            "estado_actual": "en_camino"
        }
        print(f"\nSending POST /tracking/...")
        r = requests.post(f"{BASE_URL}/tracking/", json=tracking_payload, headers=headers)
        print("Response:", r.status_code, r.text)
        try:
            msg = await asyncio.wait_for(ws_solicitud.recv(), timeout=2.0)
            print("Received on solicitud WS (tracking):", msg)
        except asyncio.TimeoutError:
            print("Timeout waiting for message on solicitud WS (tracking)")

if __name__ == '__main__':
    asyncio.run(test_ws())
