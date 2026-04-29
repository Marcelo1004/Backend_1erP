from sqlalchemy.orm import Session
from schemas.turno_tecnico import TurnoTecnicoCreate, TurnoTecnicoUpdate
from repositories.turno_tecnico_repository import TurnoTecnicoRepository


class TurnoTecnicoService:
    def __init__(self, repository: TurnoTecnicoRepository):
        self.repository = repository

    def get_by_tecnico(self, db: Session, tecnico_id: int, current_user):
        self._validate_scope_tecnico(db, current_user, tecnico_id)
        return self.repository.get_by_tecnico(db, tecnico_id)

    def get_by_sucursal(self, db: Session, sucursal_id: int, current_user):
        self._validate_scope_sucursal(db, current_user, sucursal_id)
        return self.repository.get_by_sucursal(db, sucursal_id)

    def create(self, db: Session, data: TurnoTecnicoCreate, current_user):
        self._validate_scope_tecnico(db, current_user, data.tecnico_id)
        return self.repository.create(db, data)

    def update(self, db: Session, turno_id: int, data: TurnoTecnicoUpdate, current_user):
        turno = self.repository.get_by_id(db, turno_id)
        if not turno:
            raise ValueError("Turno no encontrado.")
        self._validate_scope_tecnico(db, current_user, turno.tecnico_id)
        clean = data.model_dump(exclude_unset=True)
        return self.repository.update(db, turno_id, clean)

    def desactivar(self, db: Session, turno_id: int, current_user):
        turno = self.repository.get_by_id(db, turno_id)
        if not turno:
            raise ValueError("Turno no encontrado.")
        self._validate_scope_tecnico(db, current_user, turno.tecnico_id)
        return self.repository.desactivar(db, turno_id)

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

    def _validate_scope_sucursal(self, db: Session, current_user, sucursal_id: int):
        if current_user.is_staff:
            return
        from models.sucursal import Sucursal
        sucursal = db.query(Sucursal).filter(Sucursal.id == sucursal_id).first()
        if not sucursal or sucursal.empresa_id != current_user.empresa_id:
            raise PermissionError("Violación de Ámbito: Esta sucursal no pertenece a tu empresa.")
