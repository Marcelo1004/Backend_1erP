from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importación de Routers Modulares (Bloques A-D)
from routes.auth_routes import auth_router
from routes.rol_routes import rol_router
from routes.permiso_routes import permiso_router
from routes.rol_permiso_routes import rol_permiso_router
from routes.empresa_routes import empresa_router
from routes.sucursal_routes import sucursal_router
from routes.suscripcion_routes import suscripcion_router
from routes.usuario_routes import usuario_router
from routes.rol_usuario_routes import rol_usuario_router
from routes.notificacion_routes import notificacion_router
from routes.notificacion_usuario_routes import notificacion_usuario_router
from routes.onboarding_routes import onboarding_router

# Importación de Routers Modulares (Bloque E — Operaciones Core)
from routes.vehiculo_routes import vehiculo_router
from routes.servicio_routes import servicio_router
from routes.servicio_sucursal_routes import servicio_sucursal_router
from routes.tecnico_routes import tecnico_router
from routes.solicitud_routes import solicitud_router
from routes.asignacion_routes import asignacion_router
from routes.diagnostico_routes import diagnostico_router

# Importación de Routers Modulares (Bloque F — Documental, Analítica y Comercial)
from routes.archivo_routes import archivo_router
from routes.clasificacion_incidente_routes import clasificacion_incidente_router
from routes.recomendacion_sucursal_routes import recomendacion_sucursal_router
from routes.metodo_pago_routes import metodo_pago_router
from routes.pago_routes import pago_router
from routes.comision_routes import comision_router

# Bloque G — Geometría Operativa y Trazabilidad
from routes.especialidad_tecnico_routes import router as especialidad_router
from routes.turno_tecnico_routes import router as turno_router
from routes.tracking_tecnico_routes import router as tracking_router
from routes.bitacora_routes import router as bitacora_router
from routes.despacho_routes import router as despacho_router

# WebSocket — Notificaciones en tiempo real
from routes.websocket_routes import websocket_router

app = FastAPI(
    title="Veltra API - Atención de Emergencias Vehiculares",
    description="API Gateway principal para gestión estructural, identidades operativas y autorizaciones base.",
    version="1.0.0"
)

# CORS Policy Base
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Healthcheck Mínimo
@app.get("/", tags=["Health"])
def health_status():
    return {"app": "Veltra API", "status": "operativa", "version": "1.0.0"}

# Inyección Segmentada de Routers (Sin duplicar código, anexados al sufijo v1)
# Nota: Cada uno de estos routers ya define sus prefijos locales (ej: /usuarios, /empresas) y tags semánticos.

# Seguridad / Autorizaciones
app.include_router(auth_router, prefix="/api/v1")
app.include_router(rol_router, prefix="/api/v1")
app.include_router(permiso_router, prefix="/api/v1")
app.include_router(rol_permiso_router, prefix="/api/v1")

# Organización Estructural
app.include_router(empresa_router, prefix="/api/v1")
app.include_router(sucursal_router, prefix="/api/v1")

# Identidades y Accesos
app.include_router(suscripcion_router, prefix="/api/v1")
app.include_router(usuario_router, prefix="/api/v1")
app.include_router(rol_usuario_router, prefix="/api/v1")

# Avisos y Bandejas
app.include_router(notificacion_router, prefix="/api/v1")
app.include_router(notificacion_usuario_router, prefix="/api/v1")

# Onboarding Público
app.include_router(onboarding_router, prefix="/api/v1")

# Bloque E — Operaciones Core
app.include_router(vehiculo_router, prefix="/api/v1")
app.include_router(servicio_router, prefix="/api/v1")
app.include_router(servicio_sucursal_router, prefix="/api/v1")
app.include_router(tecnico_router, prefix="/api/v1")
app.include_router(solicitud_router, prefix="/api/v1")
app.include_router(asignacion_router, prefix="/api/v1")
app.include_router(diagnostico_router, prefix="/api/v1")

# Bloque F — Documental, Analítica y Comercial
app.include_router(archivo_router, prefix="/api/v1")
app.include_router(clasificacion_incidente_router, prefix="/api/v1")
app.include_router(recomendacion_sucursal_router, prefix="/api/v1")
app.include_router(metodo_pago_router, prefix="/api/v1")
app.include_router(pago_router, prefix="/api/v1")
app.include_router(comision_router, prefix="/api/v1")

# Bloque G — Geometría Operativa y Trazabilidad
app.include_router(especialidad_router, prefix="/api/v1")
app.include_router(turno_router, prefix="/api/v1")
app.include_router(tracking_router, prefix="/api/v1")
app.include_router(bitacora_router, prefix="/api/v1")
app.include_router(despacho_router, prefix="/api/v1")

# WebSocket
app.include_router(websocket_router, prefix="/api/v1")

# Observación:
# Omitimos db.Base.metadata.create_all(bind=engine) deliberadamente.
# Mantendremos la gobernanza de tablas sufragada estrictamente sobre la línea 
# de versionamiento dictada por Alembic.
