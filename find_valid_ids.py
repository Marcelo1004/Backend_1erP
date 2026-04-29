from sqlalchemy import create_engine, text

engine = create_engine('postgresql+psycopg2://postgres:1004@localhost:5432/veltra_db')
with engine.connect() as conn:
    tecnico = conn.execute(text("SELECT t.id, t.usuario_id, u.empresa_id FROM tecnicos t JOIN usuarios u ON t.usuario_id = u.id LIMIT 1")).fetchone()
    tecnico_id = tecnico.id
    tecnico_usuario_id = tecnico.usuario_id
    empresa_id = tecnico.empresa_id

    encargado = conn.execute(text("""
        SELECT u.id 
        FROM usuarios u
        JOIN rol_usuario ru ON u.id = ru.usuario_id
        JOIN roles r ON r.id = ru.rol_id
        WHERE u.empresa_id = :empresa_id AND r.nombre IN ('Administrador de Taller', 'Encargado de Taller')
        LIMIT 1
    """), {"empresa_id": empresa_id}).fetchone()
    encargado_id = encargado.id

    sucursal = conn.execute(text("SELECT id FROM sucursales WHERE empresa_id = :empresa_id LIMIT 1"), {"empresa_id": empresa_id}).fetchone()
    sucursal_id = sucursal.id

    servicio = conn.execute(text("SELECT id FROM servicios_sucursales WHERE sucursal_id = :sucursal_id LIMIT 1"), {"sucursal_id": sucursal_id}).fetchone()
    servicio_sucursal_id = servicio.id

    vehiculo = conn.execute(text("SELECT id FROM vehiculos LIMIT 1")).fetchone()
    vehiculo_id = vehiculo.id

    cliente = conn.execute(text("SELECT id FROM usuarios WHERE type = 'cliente' LIMIT 1")).fetchone()
    cliente_id = cliente.id

    print(f"tecnico_id: {tecnico_id}")
    print(f"tecnico_usuario_id: {tecnico_usuario_id}")
    print(f"empresa_id: {empresa_id}")
    print(f"encargado_id: {encargado_id}")
    print(f"sucursal_id: {sucursal_id}")
    print(f"servicio_sucursal_id: {servicio_sucursal_id}")
    print(f"vehiculo_id: {vehiculo_id}")
    print(f"cliente_id: {cliente_id}")
