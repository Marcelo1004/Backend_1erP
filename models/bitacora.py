from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from db import Base


class Bitacora(Base):
    """
    Registro de auditoría append-only para trazabilidad del sistema.

    REGLAS:
    - Solo INSERT. Nunca UPDATE ni DELETE.
    - Registra acciones sobre cualquier entidad del sistema.
    - El campo metadata_extra (JSONB) almacena contexto adicional estructurado.
    - Índices en entidad_tipo + entidad_id para consultas por recurso.
    - Índice en usuario_id para auditoría por actor.
    """
    __tablename__ = "bitacora"

    id = Column(Integer, primary_key=True, index=True)
    entidad_tipo = Column(String, nullable=False)       # ej: "solicitud", "asignacion", "tecnico"
    entidad_id = Column(Integer, nullable=False)
    accion = Column(String, nullable=False)             # ej: "creado", "estado_cambiado", "asignado"
    descripcion = Column(String, nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    metadata_extra = Column(JSONB, nullable=True)       # contexto adicional en JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        Index("ix_bitacora_entidad", "entidad_tipo", "entidad_id"),
        Index("ix_bitacora_usuario", "usuario_id"),
        Index("ix_bitacora_created_at", "created_at"),
    )
