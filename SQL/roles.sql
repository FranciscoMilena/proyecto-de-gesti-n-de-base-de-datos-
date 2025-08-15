-- Eliminar todos los roles anteriores para evitar errores
DROP ROLE IF EXISTS invitado_acceso;
DROP ROLE IF EXISTS admin_principal;
DROP ROLE IF EXISTS invitado;
DROP ROLE IF EXISTS invi_isacc;
DROP ROLE IF EXISTS desa_anelim;
DROP ROLE IF EXISTS admi_francis;

-- Crear los dos usuarios
CREATE USER admin_principal WITH PASSWORD 'admin123' SUPERUSER;
CREATE USER invitado_acceso WITH PASSWORD 'invitado123';

SELECT 
    rolname, 
    rolsuper as es_superusuario
FROM pg_roles
WHERE rolname IN ('admin_principal', 'invitado_acceso');
-- Asignar permisos al usuario invitado_acceso (solo lectura)
-- Asignar permisos al usuario invitado_acceso
-- Se le otorgan permisos de solo lectura (SELECT) en todas las tablas
GRANT CONNECT ON DATABASE academia_3m TO invitado_acceso;
GRANT USAGE ON SCHEMA public TO invitado_acceso;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO invitado_acceso;

-- Para permitir que los SELECT funcionen en tablas con SERIAL (IDs automáticos)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO invitado_acceso;