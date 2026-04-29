from sqlalchemy.orm import Session
from typing import List, Dict, Any
from models.enums import EstadoSolicitud


class DespachoService:
    """
    Servicio de despacho inteligente con confirmación humana.

    REGLA APROBADA:
    - sugerir_tecnicos: Sugiere candidatos ordenados por criterios, no asigna.
    - confirmar_asignacion: El encargado/admin decide y confirma — luego llama a AsignacionService.
    El técnico NUNCA se asigna automáticamente. El encargado siempre confirma.
    """

    def sugerir_tecnicos(self, db: Session, solicitud_id: int, current_user) -> List[Dict[str, Any]]:
        """
        Retorna lista de técnicos candidatos ordenados por:
        1. Match de especialidad con categoría del incidente
        2. Menor cantidad de asignaciones activas
        3. Turno activo en el momento actual
        """
        from models.solicitud import Solicitud
        from models.sucursal import Sucursal
        from models.tecnico import Tecnico
        from models.usuario import Usuario
        from models.asignacion import Asignacion
        from models.especialidad_tecnico import EspecialidadTecnico
        from models.clasificacion_incidente import ClasificacionIncidente
        from models.turno_tecnico import TurnoTecnico
        from datetime import datetime, timezone

        solicitud = db.query(Solicitud).filter(Solicitud.id == solicitud_id).first()
        if not solicitud:
            raise ValueError("Solicitud no encontrada.")

        if solicitud.estado not in (EstadoSolicitud.aceptada.value,):
            raise ValueError(
                f"Solo se pueden sugerir técnicos para solicitudes en estado 'aceptada'. "
                f"Estado actual: '{solicitud.estado}'."
            )

        # Validar scope: solo taller dueño de la sucursal o staff
        if not current_user.is_staff:
            sucursal = db.query(Sucursal).filter(Sucursal.id == solicitud.sucursal_id).first()
            if not sucursal or sucursal.empresa_id != current_user.empresa_id:
                raise PermissionError("Violación de Ámbito: Esta solicitud no pertenece a tu empresa.")

        # Obtener clasificación IA para extraer categoría del incidente
        clasificacion = db.query(ClasificacionIncidente).filter(
            ClasificacionIncidente.solicitud_id == solicitud_id
        ).first()
        categoria_incidente = clasificacion.categoria_incidente if clasificacion else None

        # Técnicos de la empresa con estado disponible
        tecnicos_empresa = (
            db.query(Tecnico)
            .join(Usuario, Tecnico.usuario_id == Usuario.id)
            .filter(
                Usuario.empresa_id == solicitud.sucursal.empresa_id if hasattr(solicitud, 'sucursal') else True,
                Tecnico.estado_operativo == "disponible"
            )
            .all()
        )

        # Si no se pudo hacer el join directo, filtrar manualmente por empresa
        if not tecnicos_empresa:
            sucursal = db.query(Sucursal).filter(Sucursal.id == solicitud.sucursal_id).first()
            empresa_id = sucursal.empresa_id if sucursal else None
            if empresa_id:
                tecnicos_empresa = (
                    db.query(Tecnico)
                    .join(Usuario, Tecnico.usuario_id == Usuario.id)
                    .filter(
                        Usuario.empresa_id == empresa_id,
                        Tecnico.estado_operativo == "disponible"
                    )
                    .all()
                )

        ahora = datetime.now(timezone.utc)
        dia_actual = ahora.weekday()  # 0=Lunes
        hora_actual = ahora.time()

        candidatos = []
        for tecnico in tecnicos_empresa:
            # Criterio 1: Match de especialidad
            tiene_especialidad_match = False
            if categoria_incidente:
                esp_match = db.query(EspecialidadTecnico).filter(
                    EspecialidadTecnico.tecnico_id == tecnico.id,
                    EspecialidadTecnico.nombre.ilike(f"%{categoria_incidente}%"),
                    EspecialidadTecnico.activo == True
                ).first()
                tiene_especialidad_match = esp_match is not None

            # Criterio 2: Asignaciones activas actuales
            asignaciones_activas = db.query(Asignacion).filter(
                Asignacion.tecnico_id == tecnico.id,
                Asignacion.estado == "aceptada"
            ).count()

            # Criterio 3: Turno activo ahora
            turno_activo = db.query(TurnoTecnico).filter(
                TurnoTecnico.tecnico_id == tecnico.id,
                TurnoTecnico.dia_semana == dia_actual,
                TurnoTecnico.activo == True,
                TurnoTecnico.hora_inicio <= hora_actual,
                TurnoTecnico.hora_fin >= hora_actual,
            ).first()

            usuario_tecnico = db.query(Usuario).filter(Usuario.id == tecnico.usuario_id).first()

            candidatos.append({
                "tecnico_id": tecnico.id,
                "usuario_id": tecnico.usuario_id,
                "nombre_completo": f"{usuario_tecnico.nombres} {usuario_tecnico.apellidos}" if usuario_tecnico else "N/A",
                "especialidad_principal": tecnico.especialidad,
                "especialidad_match": tiene_especialidad_match,
                "asignaciones_activas": asignaciones_activas,
                "tiene_turno_activo": turno_activo is not None,
                "estado_operativo": tecnico.estado_operativo,
            })

        # Ordenar: match de especialidad > turno activo > menos asignaciones
        candidatos.sort(key=lambda c: (
            not c["especialidad_match"],
            not c["tiene_turno_activo"],
            c["asignaciones_activas"]
        ))

        return candidatos

    def confirmar_asignacion(self, db: Session, solicitud_id: int, tecnico_id: int, current_user):
        """
        El encargado/admin confirma la asignación de un técnico.
        Delega al AsignacionService para respetar sus validaciones.
        """
        from services.asignacion_service import AsignacionService
        from repositories.asignacion_repository import AsignacionRepository
        from schemas.asignacion import AsignacionCreate

        asignacion_svc = AsignacionService(AsignacionRepository())
        data = AsignacionCreate(solicitud_id=solicitud_id, tecnico_id=tecnico_id)
        asignacion = asignacion_svc.crear_asignacion(db, data, current_user)

        # Registrar en bitácora
        try:
            from services.bitacora_service import BitacoraService
            from repositories.bitacora_repository import BitacoraRepository
            BitacoraService(BitacoraRepository()).registrar(
                db=db,
                entidad_tipo="solicitud",
                entidad_id=solicitud_id,
                accion="asignacion_confirmada",
                descripcion=f"Encargado confirmó asignación de técnico_id={tecnico_id} a solicitud_id={solicitud_id}.",
                usuario_id=current_user.id,
                metadata_extra={"tecnico_id": tecnico_id, "asignacion_id": asignacion.id}
            )
        except Exception:
            pass

        return asignacion
