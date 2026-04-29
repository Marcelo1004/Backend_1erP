"""feat_bloque_g_operaciones_avanzadas

Revision ID: b28ea9dc488f
Revises: f414c7277d1a
Create Date: 2026-04-27 22:48:29.520537

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'b28ea9dc488f'
down_revision: Union[str, Sequence[str], None] = 'f414c7277d1a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Corrección Empresa: nit de String a Integer
    op.execute("ALTER TABLE empresas ALTER COLUMN nit TYPE INTEGER USING nit::INTEGER")
    op.create_index(op.f('ix_empresas_nit'), 'empresas', ['nit'], unique=True)

    # 2. Corrección Sucursal: coordenadas a latitud/longitud
    op.add_column('sucursales', sa.Column('latitud', sa.Float(), nullable=True))
    op.add_column('sucursales', sa.Column('longitud', sa.Float(), nullable=True))
    op.drop_column('sucursales', 'coordenadas')

    # 3. Corrección Técnicos: renaming de estado_operativo
    op.execute("UPDATE tecnicos SET estado_operativo = 'disponible' WHERE estado_operativo = 'activo'")
    op.execute("UPDATE tecnicos SET estado_operativo = 'en_servicio' WHERE estado_operativo = 'ocupado'")
    # El default ya se cambia en el modelo, para la BD:
    op.alter_column('tecnicos', 'estado_operativo', server_default='disponible')

    # 4. Nueva Tabla: especialidades_tecnico
    op.create_table('especialidades_tecnico',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tecnico_id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(), nullable=False),
        sa.Column('descripcion', sa.String(), nullable=True),
        sa.Column('activo', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['tecnico_id'], ['tecnicos.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_especialidades_tecnico_id'), 'especialidades_tecnico', ['id'], unique=False)
    op.create_index(op.f('ix_especialidades_tecnico_tecnico_id'), 'especialidades_tecnico', ['tecnico_id'], unique=False)

    # 5. Nueva Tabla: turnos_tecnico
    op.create_table('turnos_tecnico',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tecnico_id', sa.Integer(), nullable=False),
        sa.Column('sucursal_id', sa.Integer(), nullable=False),
        sa.Column('dia_semana', sa.Integer(), nullable=False),
        sa.Column('hora_inicio', sa.Time(), nullable=False),
        sa.Column('hora_fin', sa.Time(), nullable=False),
        sa.Column('activo', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['sucursal_id'], ['sucursales.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tecnico_id'], ['tecnicos.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_turnos_tecnico_id'), 'turnos_tecnico', ['id'], unique=False)
    op.create_index(op.f('ix_turnos_tecnico_tecnico_id'), 'turnos_tecnico', ['tecnico_id'], unique=False)
    op.create_index(op.f('ix_turnos_tecnico_sucursal_id'), 'turnos_tecnico', ['sucursal_id'], unique=False)

    # 6. Nueva Tabla: tracking_tecnico
    op.create_table('tracking_tecnico',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('solicitud_id', sa.Integer(), nullable=False),
        sa.Column('tecnico_id', sa.Integer(), nullable=False),
        sa.Column('latitud', sa.Float(), nullable=False),
        sa.Column('longitud', sa.Float(), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['solicitud_id'], ['solicitudes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tecnico_id'], ['tecnicos.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_tracking_tecnico_id'), 'tracking_tecnico', ['id'], unique=False)
    op.create_index('ix_tracking_solicitud_timestamp', 'tracking_tecnico', ['solicitud_id', 'timestamp'], unique=False)
    op.create_index('ix_tracking_tecnico_timestamp', 'tracking_tecnico', ['tecnico_id', 'timestamp'], unique=False)

    # 7. Nueva Tabla: bitacora
    op.create_table('bitacora',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('entidad_tipo', sa.String(), nullable=False),
        sa.Column('entidad_id', sa.Integer(), nullable=False),
        sa.Column('accion', sa.String(), nullable=False),
        sa.Column('descripcion', sa.String(), nullable=False),
        sa.Column('usuario_id', sa.Integer(), nullable=True),
        sa.Column('metadata_extra', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_bitacora_id'), 'bitacora', ['id'], unique=False)
    op.create_index('ix_bitacora_entidad', 'bitacora', ['entidad_tipo', 'entidad_id'], unique=False)
    op.create_index('ix_bitacora_usuario', 'bitacora', ['usuario_id'], unique=False)
    op.create_index('ix_bitacora_created_at', 'bitacora', ['created_at'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_bitacora_created_at', table_name='bitacora')
    op.drop_index('ix_bitacora_usuario', table_name='bitacora')
    op.drop_index('ix_bitacora_entidad', table_name='bitacora')
    op.drop_index(op.f('ix_bitacora_id'), table_name='bitacora')
    op.drop_table('bitacora')

    op.drop_index('ix_tracking_tecnico_timestamp', table_name='tracking_tecnico')
    op.drop_index('ix_tracking_solicitud_timestamp', table_name='tracking_tecnico')
    op.drop_index(op.f('ix_tracking_tecnico_id'), table_name='tracking_tecnico')
    op.drop_table('tracking_tecnico')

    op.drop_index(op.f('ix_turnos_tecnico_sucursal_id'), table_name='turnos_tecnico')
    op.drop_index(op.f('ix_turnos_tecnico_tecnico_id'), table_name='turnos_tecnico')
    op.drop_index(op.f('ix_turnos_tecnico_id'), table_name='turnos_tecnico')
    op.drop_table('turnos_tecnico')

    op.drop_index(op.f('ix_especialidades_tecnico_tecnico_id'), table_name='especialidades_tecnico')
    op.drop_index(op.f('ix_especialidades_tecnico_id'), table_name='especialidades_tecnico')
    op.drop_table('especialidades_tecnico')

    op.alter_column('tecnicos', 'estado_operativo', server_default='activo')
    op.execute("UPDATE tecnicos SET estado_operativo = 'activo' WHERE estado_operativo = 'disponible'")
    op.execute("UPDATE tecnicos SET estado_operativo = 'ocupado' WHERE estado_operativo = 'en_servicio'")

    op.add_column('sucursales', sa.Column('coordenadas', sa.String(), nullable=True))
    op.drop_column('sucursales', 'longitud')
    op.drop_column('sucursales', 'latitud')

    op.drop_index(op.f('ix_empresas_nit'), table_name='empresas')
    op.execute("ALTER TABLE empresas ALTER COLUMN nit TYPE VARCHAR")
