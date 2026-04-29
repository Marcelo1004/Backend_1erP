from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from repositories.bitacora_repository import BitacoraRepository


class BitacoraService:
    """
    Servicio de trazabilidad append-only.
    No altera ninguna lógica de negocio existente — solo agrega eventos.
    """

    def __init__(self, repository: BitacoraRepository):
        self.repository = repository

    def registrar(
        self,
        db: Session,
        entidad_tipo: str,
        entidad_id: int,
        accion: str,
        descripcion: str,
        usuario_id: Optional[int] = None,
        metadata_extra: Optional[Dict[str, Any]] = None,
    ):
        try:
            return self.repository.registrar(
                db=db,
                entidad_tipo=entidad_tipo,
                entidad_id=entidad_id,
                accion=accion,
                descripcion=descripcion,
                usuario_id=usuario_id,
                metadata_extra=metadata_extra,
            )
        except Exception as e:
            # La bitácora nunca debe bloquear el flujo principal
            print(f"[BITACORA] Error al registrar evento {accion} en {entidad_tipo}/{entidad_id}: {str(e)}")
            return None

    def get_historial_entidad(self, db: Session, entidad_tipo: str, entidad_id: int, current_user):
        if not current_user.is_staff:
            raise PermissionError("Solo el staff puede consultar la bitácora.")
        return self.repository.get_by_entidad(db, entidad_tipo, entidad_id)

    def get_historial_usuario(self, db: Session, usuario_id: int, current_user):
        if not current_user.is_staff:
            raise PermissionError("Solo el staff puede consultar la bitácora.")
        return self.repository.get_by_usuario(db, usuario_id)

    def get_all(self, db: Session, skip: int, limit: int, current_user):
        if not current_user.is_staff:
            raise PermissionError("Solo el staff puede consultar la bitácora.")
        return self.repository.get_all_paginado(db, skip, limit)
