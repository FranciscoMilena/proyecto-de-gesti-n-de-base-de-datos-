--Funciones
-- 1. Función para obtener estudiantes con filtros y paginación
CREATE OR REPLACE FUNCTION obtener_estudiantes_func(
    p_busqueda VARCHAR, 
    p_genero VARCHAR, 
    p_limite INT, 
    p_offset INT
)
RETURNS TABLE(
    student_id INT, 
    first_name VARCHAR, 
    last_name VARCHAR, 
    date_of_birth DATE, 
    gender VARCHAR, 
    address VARCHAR, 
    phone_number VARCHAR, 
    email VARCHAR, 
    enrollment_date DATE, 
    medical_conditions TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.student_id, 
        s.first_name, 
        s.last_name, 
        s.date_of_birth, 
        s.gender, 
        s.address, 
        s.phone_number, 
        s.email, 
        s.enrollment_date, 
        s.medical_conditions
    FROM Students s
    WHERE 
        (p_busqueda IS NULL OR LOWER(s.first_name) LIKE '%' || p_busqueda || '%' OR LOWER(s.last_name) LIKE '%' || p_busqueda || '%' OR LOWER(s.email) LIKE '%' || p_busqueda || '%')
        AND (p_genero IS NULL OR p_genero = 'Todos' OR s.gender = p_genero)
    ORDER BY s.student_id
    LIMIT p_limite OFFSET p_offset;
END;
$$ LANGUAGE plpgsql;

-- 2. Función para contar el total de estudiantes
CREATE OR REPLACE FUNCTION contar_estudiantes_func(
    p_busqueda VARCHAR, 
    p_genero VARCHAR
)
RETURNS BIGINT AS $$
DECLARE
    estudiantes_count BIGINT;
BEGIN
    SELECT COUNT(*)
    INTO estudiantes_count
    FROM Students s
    WHERE 
        (p_busqueda IS NULL OR LOWER(s.first_name) LIKE '%' || p_busqueda || '%' OR LOWER(s.last_name) LIKE '%' || p_busqueda || '%' OR LOWER(s.email) LIKE '%' || p_busqueda || '%')
        AND (p_genero IS NULL OR p_genero = 'Todos' OR s.gender = p_genero);
    
    RETURN estudiantes_count;
END;
$$ LANGUAGE plpgsql;

-- 3. Función para insertar un nuevo estudiante
CREATE OR REPLACE FUNCTION insertar_estudiante_func(
    p_first_name VARCHAR, 
    p_last_name VARCHAR, 
    p_date_of_birth DATE, 
    p_gender VARCHAR, 
    p_address VARCHAR, 
    p_phone_number VARCHAR, 
    p_email VARCHAR, 
    p_medical_conditions TEXT
)
RETURNS BOOLEAN AS $$
BEGIN
    INSERT INTO Students (first_name, last_name, date_of_birth, gender, address, phone_number, email, enrollment_date, medical_conditions)
    VALUES (p_first_name, p_last_name, p_date_of_birth, p_gender, p_address, p_phone_number, p_email, CURRENT_DATE, p_medical_conditions);
    RETURN TRUE;
EXCEPTION
    WHEN OTHERS THEN
        RETURN FALSE;
END;
$$ LANGUAGE plpgsql;

-- 4. Función para obtener las dependencias de un estudiante
CREATE OR REPLACE FUNCTION obtener_dependencias_estudiante_func(p_student_id INT)
RETURNS TABLE(inscripciones BIGINT, pagos BIGINT) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        (SELECT COUNT(*) FROM Enrollments WHERE student_id = p_student_id) AS inscripciones,
        (SELECT COUNT(*) FROM Payments WHERE student_id = p_student_id) AS pagos;
END;
$$ LANGUAGE plpgsql;

select * from Students




