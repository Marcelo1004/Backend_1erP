from sqlalchemy.orm import Session
from models.tracking_tecnico import TrackingTecnico
from schemas.tracking_tecnico import TrackingTecnicoCreate


class TrackingTecnicoRepository:
    def create(self, db: Session, tecnico_id: int, data: TrackingTecnicoCreate):
        """Inserta una nueva fila de tracking — append-only, sin update."""
        obj = TrackingTecnico(
            solicitud_id=data.solicitud_id,
            tecnico_id=tecnico_id,
            latitud=data.latitud,
            longitud=data.longitud
        )
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def get_historial_by_solicitud(self, db: Session, solicitud_id: int):
        """Historial completo ordenado por timestamp ascendente."""
        return (
            db.query(TrackingTecnico)
            .filter(TrackingTecnico.solicitud_id == solicitud_id)
            .order_by(TrackingTecnico.timestamp.asc())
            .all()
        )

    def get_ultima_ubicacion(self, db: Session, solicitud_id: int):
        """Última ubicación reportada para la solicitud."""
        return (
            db.query(TrackingTecnico)
            .filter(TrackingTecnico.solicitud_id == solicitud_id)
            .order_by(TrackingTecnico.timestamp.desc())
            .first()
        )

    def get_recientes_by_tecnico(self, db: Session, tecnico_id: int, limit: int = 10):
        """Últimas N ubicaciones del técnico (sin filtrar por solicitud)."""
        return (
            db.query(TrackingTecnico)
            .filter(TrackingTecnico.tecnico_id == tecnico_id)
            .order_by(TrackingTecnico.timestamp.desc())
            .limit(limit)
            .all()
        )
