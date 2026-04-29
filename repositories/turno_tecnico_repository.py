from sqlalchemy.orm import Session
from models.turno_tecnico import TurnoTecnico
from schemas.turno_tecnico import TurnoTecnicoCreate


class TurnoTecnicoRepository:
    def get_by_id(self, db: Session, turno_id: int):
        return db.query(TurnoTecnico).filter(TurnoTecnico.id == turno_id).first()

    def get_by_tecnico(self, db: Session, tecnico_id: int):
        return db.query(TurnoTecnico).filter(TurnoTecnico.tecnico_id == tecnico_id).all()

    def get_activos_by_tecnico_y_dia(self, db: Session, tecnico_id: int, dia_semana: int):
        return db.query(TurnoTecnico).filter(
            TurnoTecnico.tecnico_id == tecnico_id,
            TurnoTecnico.dia_semana == dia_semana,
            TurnoTecnico.activo == True
        ).all()

    def get_by_sucursal(self, db: Session, sucursal_id: int):
        return db.query(TurnoTecnico).filter(
            TurnoTecnico.sucursal_id == sucursal_id,
            TurnoTecnico.activo == True
        ).all()

    def create(self, db: Session, data: TurnoTecnicoCreate):
        obj = TurnoTecnico(**data.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, turno_id: int, data: dict):
        obj = self.get_by_id(db, turno_id)
        if obj:
            for key, value in data.items():
                setattr(obj, key, value)
            db.commit()
            db.refresh(obj)
        return obj

    def desactivar(self, db: Session, turno_id: int):
        return self.update(db, turno_id, {"activo": False})
