from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from models.bitacora import Bitacora


class BitacoraRepository:
    """
    Repositorio estrictamente append-only.
    Solo expone 'registrar' — sin update, sin delete.
    """

    def registrar(
        self,
        db: Session,
        entidad_tipo: str,
        entidad_id: int,
        accion: str,
        descripcion: str,
        usuario_id: Optional[int] = None,
        metadata_extra: Optional[Dict[str, Any]] = None,
    ) -> Bitacora:
        obj = Bitacora(
            entidad_tipo=entidad_tipo,
            entidad_id=entidad_id,
            accion=accion,
            descripcion=descripcion,
            usuario_id=usuario_id,
            metadata_extra=metadata_extra,
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def get_by_entidad(self, db: Session, entidad_tipo: str, entidad_id: int, limit: int = 100):
        return (
            db.query(Bitacora)
            .filter(Bitacora.entidad_tipo == entidad_tipo, Bitacora.entidad_id == entidad_id)
            .order_by(Bitacora.created_at.asc())
            .limit(limit)
            .all()
        )

    def get_by_usuario(self, db: Session, usuario_id: int, limit: int = 100):
        return (
            db.query(Bitacora)
            .filter(Bitacora.usuario_id == usuario_id)
            .order_by(Bitacora.created_at.desc())
            .limit(limit)
            .all()
        )

    def get_all_paginado(self, db: Session, skip: int = 0, limit: int = 50):
        return (
            db.query(Bitacora)
            .order_by(Bitacora.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
