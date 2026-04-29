from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from db import Base


class TrackingTecnico(Base):
    """
    Historial append-only de ubicaciones del técnico en contexto de una solicitud activa.

    REGLAS:
    - Solo se inserta, nunca se actualiza ni elimina.
    - El técnico debe tener la solicitud asignada y aceptada para poder reportar.
    - El cliente puede ver el tracking solo desde que el técnico acepta hasta que finaliza.
    - Índices compuestos para rendimiento en consultas de historial y última posición.
    """
    __tablename__ = "tracking_tecnico"

    id = Column(Integer, primary_key=True, index=True)
    solicitud_id = Column(Integer, ForeignKey("solicitudes.id", ondelete="CASCADE"), nullable=False)
    tecnico_id = Column(Integer, ForeignKey("tecnicos.id", ondelete="CASCADE"), nullable=False)
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        # Índice compuesto para consultas de historial por solicitud (ordenadas por tiempo)
        Index("ix_tracking_solicitud_timestamp", "solicitud_id", "timestamp"),
        # Índice compuesto para última ubicación de un técnico activo
        Index("ix_tracking_tecnico_timestamp", "tecnico_id", "timestamp"),
    )
