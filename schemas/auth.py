from pydantic import BaseModel
from typing import List, Optional

class Token(BaseModel):
    access_token: str
    token_type: str
    
class TokenData(BaseModel):
    usuario_id: Optional[int] = None
    permisos_efectivos: List[str] = []

class LoginRequest(BaseModel):
    email: str
    password: str

class AuthMeResponse(BaseModel):
    usuario_id: int
    email: str
    rol: str
    cliente_id: Optional[int] = None
    tecnico_id: Optional[int] = None
    empresa_id: Optional[int] = None
    sucursal_id: Optional[int] = None
