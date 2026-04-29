from sqlalchemy.orm import Session
from schemas.tracking_tecnico import TrackingTecnicoCreate
from repositories.tracking_tecnico_repository import TrackingTecnicoRepository
from models.enums import EstadoAsignacion


class TrackingTecnicoService:
    def __init__(self, repository: TrackingTecnicoRepository):
        self.repository = repository

    def reportar_ubicacion(self, db: Session, data: TrackingTecnicoCreate, current_user):
        """
        Solo el técnico asignado y con asignación aceptada puede reportar ubicación.
        La solicitud debe estar en estado activo (en_camino, punto_encuentro, trabajo_en_proceso).
        """
        from models.tecnico import Tecnico
        from models.asignacion import Asignacion
        from models.solicitud import Solicitud
        from models.enums import EstadoSolicitud

        # Verificar que el usuario es el técnico de esta solicitud
        tecnico = db.query(Tecnico).filter(Tecnico.usuario_id == current_user.id).first()
        if not tecnico:
            raise PermissionError("Solo un técnico registrado puede reportar ubicación.")

        # Verificar asignación activa para esta solicitud
        asignacion = db.query(Asignacion).filter(
            Asignacion.solicitud_id == data.solicitud_id,
            Asignacion.tecnico_id == tecnico.id,
            Asignacion.estado == EstadoAsignacion.aceptada.value
        ).first()
        if not asignacion:
            raise PermissionError(
                "Solo el técnico con asignación aceptada puede reportar ubicación para esta solicitud."
            )

        # Verificar que la solicitud está en estado operativo activo
        solicitud = db.query(Solicitud).filter(Solicitud.id == data.solicitud_id).first()
        estados_activos = {
            EstadoSolicitud.tecnico_asignado.value,
            EstadoSolicitud.en_camino.value,
            EstadoSolicitud.punto_encuentro.value,
            EstadoSolicitud.trabajo_en_proceso.value,
        }
        if solicitud.estado not in estados_activos:
            raise ValueError(
                f"No se puede reportar ubicación para una solicitud en estado '{solicitud.estado}'."
            )

        return self.repository.create(db, tecnico.id, data)

    def get_historial(self, db: Session, solicitud_id: int, current_user):
        """
        Cliente puede ver solo si hay asignación aceptada.
        Taller (empresa) puede ver siempre dentro de su scope.
        Staff puede ver todo.
        """
        self._validate_scope_lectura(db, current_user, solicitud_id)
        return self.repository.get_historial_by_solicitud(db, solicitud_id)

    def get_ultima_ubicacion(self, db: Session, solicitud_id: int, current_user):
        """Retorna la última posición conocida del técnico para esta solicitud."""
        self._validate_scope_lectura(db, current_user, solicitud_id)
        ubicacion = self.repository.get_ultima_ubicacion(db, solicitud_id)
        if not ubicacion:
            raise ValueError("Sin datos de ubicación para esta solicitud.")
        return ubicacion

    def _validate_scope_lectura(self, db: Session, current_user, solicitud_id: int):
        if current_user.is_staff:
            return
        from models.solicitud import Solicitud
        from models.asignacion import Asignacion
        solicitud = db.query(Solicitud).filter(Solicitud.id == solicitud_id).first()
        if not solicitud:
            raise ValueError("Solicitud no encontrada.")

        # Cliente: solo puede ver tracking de sus propias solicitudes y solo si hay asignación aceptada
        if current_user.type == "cliente":
            if solicitud.cliente_id != current_user.id:
                raise PermissionError("Violación de Ámbito: No tienes acceso a esta solicitud.")
            asignacion_activa = db.query(Asignacion).filter(
                Asignacion.solicitud_id == solicitud_id,
                Asignacion.estado == EstadoAsignacion.aceptada.value
            ).first()
            if not asignacion_activa:
                raise PermissionError(
                    "El tracking no está disponible hasta que el técnico acepte la asignación."
                )
            return

        # Empresa/taller: solo solicitudes de su empresa
        if current_user.empresa_id:
            from models.sucursal import Sucursal
            sucursal = db.query(Sucursal).filter(Sucursal.id == solicitud.sucursal_id).first()
            if not sucursal or sucursal.empresa_id != current_user.empresa_id:
                raise PermissionError("Violación de Ámbito: Esta solicitud no pertenece a tu empresa.")
