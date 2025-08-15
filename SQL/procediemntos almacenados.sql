--Procediemnto Almaceado
--Borra todos los registros existentes en la tabla ReporteSimple.

--Vuelve a insertar datos actualizados en la tabla, basándose en la información de las tablas principales como Classes, Instructors y Enrollments.

--Calcula dinámicamente métricas como el número de estudiantes inscritos, el porcentaje de ocupación y los ingresos mensuales para cada clase.

--Asigna un estado (LLENA, DISPONIBLE o VACIA) a cada clase en función de su ocupación.

--Registra la fecha y hora de la última actualización.

--1.Finalmente, guarda los cambios en la base de datos (hace un commit).
CREATE OR REPLACE PROCEDURE actualizar_reporte_simple()
LANGUAGE plpgsql
AS $$
BEGIN
    TRUNCATE TABLE ReporteSimple;
    
    INSERT INTO ReporteSimple (
        nombre_clase,
        instructor,
        dia_semana, -- <-- La columna en ReporteSimple
        estudiantes_inscritos,
        capacidad_maxima,
        porcentaje_ocupacion,
        ingresos_mensuales,
        estado,
        fecha_actualizacion
    )
    SELECT
        c.class_name AS nombre_clase,
        CONCAT(i.first_name, ' ', i.last_name) AS instructor,
        c.schedule_day AS dia_semana, -- <-- CORRECCIÓN: Usar 'schedule_day'
        COUNT(e.enrollment_id) AS estudiantes_inscritos,
        c.max_capacity AS capacidad_maxima,
        (COUNT(e.enrollment_id)::NUMERIC / c.max_capacity::NUMERIC) * 100 AS porcentaje_ocupacion,
        COUNT(e.enrollment_id) * c.price_per_month AS ingresos_mensuales, -- <-- CORRECCIÓN: Usar 'price_per_month'
        CASE
            WHEN COUNT(e.enrollment_id) = c.max_capacity THEN 'LLENA'
            WHEN COUNT(e.enrollment_id) = 0 THEN 'VACIA'
            ELSE 'DISPONIBLE'
        END AS estado,
        NOW() AS fecha_actualizacion
    FROM Classes c
    LEFT JOIN Instructors i ON c.instructor_id = i.instructor_id
    LEFT JOIN Enrollments e ON c.class_id = e.class_id
    GROUP BY c.class_id, i.instructor_id;
END;
$$;

--2. Obetener reporte simple

CREATE OR REPLACE FUNCTION obtener_reporte_completo()
RETURNS TABLE (
    nombre_clase VARCHAR(100), -- Coincide con VARCHAR(100) de ReporteSimple
    instructor VARCHAR(100),   -- Coincide con VARCHAR(100) de ReporteSimple
    dia_semana VARCHAR(15),    -- Coincide con VARCHAR(15) de ReporteSimple
    estudiantes_inscritos INTEGER, -- Coincide con INTEGER de ReporteSimple
    capacidad_maxima INTEGER,  -- Coincide con INTEGER de ReporteSimple
    porcentaje_ocupacion DECIMAL(5,2), -- Coincide con DECIMAL(5,2) de ReporteSimple
    ingresos_mensuales DECIMAL(10,2), -- Coincide con DECIMAL(10,2) de ReporteSimple
    estado VARCHAR(20),        -- Coincide con VARCHAR(20) de ReporteSimple
    fecha_actualizacion TIMESTAMP -- Coincide con TIMESTAMP (WITHOUT TIME ZONE) de ReporteSimple
)
AS $$
BEGIN
    RETURN QUERY
    SELECT
        rs.nombre_clase,
        rs.instructor,
        rs.dia_semana,
        rs.estudiantes_inscritos,
        rs.capacidad_maxima,
        rs.porcentaje_ocupacion,
        rs.ingresos_mensuales,
        rs.estado,
        rs.fecha_actualizacion
    FROM ReporteSimple rs
    ORDER BY rs.estudiantes_inscritos DESC;
END;
$$ LANGUAGE plpgsql;


--3. Este procedimiento almacenado actualiza los datos de un instructor existente.

CREATE OR REPLACE PROCEDURE actualizar_datos_instructor(
    p_first_name VARCHAR(50),
    p_last_name VARCHAR(50),
    p_phone_number VARCHAR(20),
    p_email VARCHAR(100),
    p_specialty VARCHAR(50),
    p_instructor_id INTEGER
)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE Instructors 
    SET first_name = p_first_name, 
        last_name = p_last_name, 
        phone_number = p_phone_number, 
        email = p_email, 
        specialty = p_specialty
    WHERE instructor_id = p_instructor_id;
END;
$$;
select * from Instructors 
--4. Este procedimiento almacenado elimina un instructor por su ID. 
--La base de datos tiene una relación segura, por lo que las clases asignadas a este instructor 
--tendrán su instructor_id establecido en NULL automáticamente.

CREATE OR REPLACE PROCEDURE eliminar_instructor_por_id(
    p_instructor_id INTEGER
)
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM Instructors 
    WHERE instructor_id = p_instructor_id;
END;
$$;