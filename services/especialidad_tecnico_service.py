from sqlalchemy.orm import Session
from schemas.especialidad_tecnico import EspecialidadTecnicoCreate, EspecialidadTecnicoUpdate
from repositories.especialidad_tecnico_repository import EspecialidadTecnicoRepository


class EspecialidadTecnicoService:
    def __init__(self, repository: EspecialidadTecnicoRepository):
        self.repository = repository

    def get_by_tecnico(self, db: Session, tecnico_id: int, current_user):
        self._validate_scope_tecnico(db, current_user, tecnico_id)
        return self.repository.get_by_tecnico(db, tecnico_id)

    def create(self, db: Session, data: EspecialidadTecnicoCreate, current_user):
        self._validate_scope_tecnico(db, current_user, data.tecnico_id)
        return self.repository.create(db, data)

    def update(self, db: Session, esp_id: int, data: EspecialidadTecnicoUpdate, current_user):
        esp = self.repository.get_by_id(db, esp_id)
        if not esp:
            raise ValueError("Especialidad no encontrada.")
        self._validate_scope_tecnico(db, current_user, esp.tecnico_id)
        clean = data.model_dump(exclude_unset=True)
        return self.repository.update(db, esp_id, clean)

    def desactivar(self, db: Session, esp_id: int, current_user):
        esp = self.repository.get_by_id(db, esp_id)
        if not esp:
            raise ValueError("Especialidad no encontrada.")
        self._validate_scope_tecnico(db, current_user, esp.tecnico_id)
        return self.repository.desactivar(db, esp_id)

    def _validate_scope_tecnico(self, db: Session, current_user, tecnico_id: int):
        if current_user.is_staff:
            return
        from models.tecnico import Tecnico
        from models.usuario import Usuario
        tecnico = db.query(Tecnico).filter(Tecnico.id == tecnico_id).first()
        if not tecnico:
            raise ValueError("Técnico no encontrado.")
        usuario_tecnico = db.query(Usuario).filter(Usuario.id == tecnico.usuario_id).first()
        if not usuario_tecnico or usuario_tecnico.empresa_id != current_user.empresa_id:
            raise PermissionError("Violación de Ámbito: Este técnico no pertenece a tu empresa.")
