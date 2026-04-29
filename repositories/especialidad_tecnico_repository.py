from sqlalchemy.orm import Session
from models.especialidad_tecnico import EspecialidadTecnico
from schemas.especialidad_tecnico import EspecialidadTecnicoCreate


class EspecialidadTecnicoRepository:
    def get_by_id(self, db: Session, esp_id: int):
        return db.query(EspecialidadTecnico).filter(EspecialidadTecnico.id == esp_id).first()

    def get_by_tecnico(self, db: Session, tecnico_id: int):
        return db.query(EspecialidadTecnico).filter(
            EspecialidadTecnico.tecnico_id == tecnico_id
        ).all()

    def get_activas_by_tecnico(self, db: Session, tecnico_id: int):
        return db.query(EspecialidadTecnico).filter(
            EspecialidadTecnico.tecnico_id == tecnico_id,
            EspecialidadTecnico.activo == True
        ).all()

    def create(self, db: Session, data: EspecialidadTecnicoCreate):
        obj = EspecialidadTecnico(**data.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, esp_id: int, data: dict):
        obj = self.get_by_id(db, esp_id)
        if obj:
            for key, value in data.items():
                setattr(obj, key, value)
            db.commit()
            db.refresh(obj)
        return obj

    def desactivar(self, db: Session, esp_id: int):
        return self.update(db, esp_id, {"activo": False})
