--vistas
--1Esta vista actúa como una tabla virtual que ya une la información de las tablas Enrollments, 
--Students y Classes. 
--Así, en lugar de usar JOINs en tu código, solo necesitas 
--hacer un SELECT simple a esta vista.
CREATE OR REPLACE VIEW Inscripciones_Detalle AS
SELECT
    e.enrollment_id,
    e.enrollment_date,
    e.status,
    s.student_id,
    CONCAT(s.first_name, ' ', s.last_name) AS student_name,
    c.class_id,
    c.class_name
FROM Enrollments AS e
LEFT JOIN Students AS s ON e.student_id = s.student_id
LEFT JOIN Classes AS c ON e.class_id = c.class_id;
select * from Inscripciones_Detalle

--2Esta vista calcula la cantidad de estudiantes inscritos y 
--el porcentaje de ocupación para cada clase. Esto elimina la 
--necesidad de realizar cálculos de agregación complejos (COUNT, GROUP BY)
--en tu código Python, lo que lo hace más sencillo.

CREATE OR REPLACE VIEW Clases_Ocupacion AS
SELECT
    c.class_id,
    c.class_name,
    c.max_capacity,
    COUNT(e.student_id) AS estudiantes_inscritos,
    (COUNT(e.student_id)::DECIMAL / c.max_capacity) * 100 AS porcentaje_ocupacion
FROM Classes AS c
LEFT JOIN Enrollments AS e ON c.class_id = e.class_id AND e.status = 'Activo'
GROUP BY c.class_id, c.class_name, c.max_capacity
ORDER BY estudiantes_inscritos DESC;
