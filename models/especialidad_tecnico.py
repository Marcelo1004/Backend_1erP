from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from db import Base


class EspecialidadTecnico(Base):
    """
    Especialidades múltiples por técnico.
    Un técnico puede tener N especialidades (ej: 'motor', 'eléctrico', 'frenos').
    Usadas por DespachoService para matching inteligente con la categoría del incidente.
    """
    __tablename__ = "especialidades_tecnico"

    id = Column(Integer, primary_key=True, index=True)
    tecnico_id = Column(Integer, ForeignKey("tecnicos.id", ondelete="CASCADE"), nullable=False, index=True)
    nombre = Column(String, nullable=False)          # ej: "motor", "frenos", "electrico"
    descripcion = Column(String, nullable=True)
    activo = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
