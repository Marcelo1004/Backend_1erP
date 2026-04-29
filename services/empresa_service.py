from sqlalchemy.orm import Session
from schemas.empresa import EmpresaCreate, EmpresaUpdate
from repositories.empresa_repository import EmpresaRepository
from services.bitacora_service import BitacoraService
from repositories.bitacora_repository import BitacoraRepository

_bitacora = BitacoraService(BitacoraRepository())

class EmpresaService:
    def __init__(self, repository: EmpresaRepository):
        self.repository = repository

    def get_empresas(self, db: Session, current_user):
        from models.empresa import Empresa
        if current_user.is_staff:
            return self.repository.get_all(db)
        elif current_user.empresa_id:
            return db.query(Empresa).filter(Empresa.id == current_user.empresa_id).all()
        return []

    def get_empresa(self, db: Session, empresa_id: int, current_user):
        self._validate_scope(current_user, empresa_id)
        empresa = self.repository.get_by_id(db, empresa_id)
        if not empresa:
            raise ValueError(f"Empresa con ID {empresa_id} no existe.")
        return empresa
        
    def _validate_scope(self, current_user, empresa_id):
        if not current_user.is_staff and current_user.empresa_id != empresa_id:
            raise PermissionError("Violación de Ámbito: Acceso denegado a esta empresa.")

    def create_empresa(self, db: Session, data: EmpresaCreate):
        existing = self.repository.get_by_nit(db, data.nit)
        if existing:
            raise ValueError(f"Ya existe una empresa con ese NIT: '{data.nit}'")
        empresa = self.repository.create(db, data)
        _bitacora.registrar(db, "empresa", empresa.id, "creada",
            f"Empresa '{empresa.nombre}' creada con NIT {empresa.nit}.")
        return empresa

    def update_empresa(self, db: Session, empresa_id: int, data: EmpresaUpdate, current_user):
        self._validate_scope(current_user, empresa_id)
        empresa = self.repository.get_by_id(db, empresa_id)
        if not empresa:
            raise ValueError("La empresa especificada no existe.")
            
        # Validar lógica cruzada: Si cambia el nit, que no amanse el de otro
        if data.nit and data.nit != empresa.nit:
            if self.repository.get_by_nit(db, data.nit):
                raise ValueError("El NIT propuesto ya figura como activo bajo el dominio de otra empresa.")
                
        # Exclude unset extrae un diccionario limpisimo sin meter falsos None
        clean_update = data.model_dump(exclude_unset=True)
        empresa = self.repository.update(db, empresa_id, clean_update)
        _bitacora.registrar(db, "empresa", empresa_id, "actualizada",
            f"Empresa {empresa_id} actualizada. Campos: {list(clean_update.keys())}")
        return empresa

    def soft_delete_empresa(self, db: Session, empresa_id: int, current_user):
        self._validate_scope(current_user, empresa_id)
        empresa = self.repository.get_by_id(db, empresa_id)
        if not empresa:
            raise ValueError("Empresa no encontrada")
        result = self.repository.logical_delete(db, empresa_id)
        _bitacora.registrar(db, "empresa", empresa_id, "inactivada",
            f"Empresa {empresa_id} marcada como inactiva.")
        return result
