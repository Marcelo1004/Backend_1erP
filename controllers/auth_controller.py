from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime

from schemas.auth import LoginRequest, Token
from services.auth_service import AuthService, auth_service_dep, get_current_user
from repositories.usuario_repository import UsuarioRepository
from db import get_db

auth_controller = APIRouter()
security = HTTPBearer()

def get_user_repo():
    return UsuarioRepository()

@auth_controller.post("/login", response_model=Token)
def login(
    request: LoginRequest, 
    db: Session = Depends(get_db),
    auth_svc: AuthService = Depends(auth_service_dep),
    repo: UsuarioRepository = Depends(get_user_repo)
):
    # Verificación en minúscula transversal
    user = repo.get_by_correo(db, request.email.lower())
    
    if not user:
        raise HTTPException(status_code=401, detail="Datos de credencial inválidos.")
        
    if not user.is_active:
        raise HTTPException(status_code=401, detail="La cuenta está actualmente inhabilitada.")
        
    if not auth_svc.verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Datos de credencial inválidos.")
        
    token = auth_svc.create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}

@auth_controller.post("/logout")
def logout(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db),
    repo: UsuarioRepository = Depends(get_user_repo)
):
    # Extrae el identitario, intercepta la Base y forja el evento en el Last-Con
    repo.update_last_con(db, current_user.id, datetime.utcnow())
    return {"message": "Sesión Cerrada. Desconexión temporal estampada con éxito."}

from schemas.auth import AuthMeResponse
from models.rol_usuario import RolUsuario
from models.rol import Rol
from models.tecnico import Tecnico

@auth_controller.get("/me", response_model=AuthMeResponse)
def get_me(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Obtain roles
    roles = db.query(Rol.nombre).join(RolUsuario).filter(RolUsuario.usuario_id == current_user.id).all()
    roles_nombres = [r[0].lower() for r in roles]
    
    # Determine primary role
    primary_rol = "cliente"
    if "superuser" in roles_nombres:
        primary_rol = "superuser"
    elif "moderador" in roles_nombres:
        primary_rol = "moderador"
    elif "administrador_taller" in roles_nombres:
        primary_rol = "administrador_taller"
    elif "encargado_taller" in roles_nombres:
        primary_rol = "encargado_taller"
    elif "tecnico" in roles_nombres:
        primary_rol = "tecnico"
    elif "cliente" in roles_nombres:
        primary_rol = "cliente"
    elif roles_nombres:
        primary_rol = roles_nombres[0]
    
    # Determine cliente_id
    cliente_id = current_user.id if primary_rol == "cliente" else None
    
    # Determine tecnico_id
    tecnico_id = None
    if primary_rol == "tecnico":
        tecnico = db.query(Tecnico).filter(Tecnico.usuario_id == current_user.id).first()
        if tecnico:
            tecnico_id = tecnico.id
        
    print(f"DEBUG: primary_rol={primary_rol}, current_user_id={current_user.id}, cliente_id={cliente_id}, tecnico_id={tecnico_id}")
    return AuthMeResponse(
        usuario_id=current_user.id,
        email=current_user.correo,
        rol=primary_rol,
        cliente_id=cliente_id,
        tecnico_id=tecnico_id,
        empresa_id=current_user.empresa_id,
        sucursal_id=current_user.sucursal_id
    )
