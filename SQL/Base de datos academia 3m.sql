-- ========================================
-- ESQUEMA SIMPLE PERO SEGURO
-- Academia 3M - Tablas normales con relaciones seguras
-- ========================================
select * from students; 
-- Limpiar si existe
DROP TABLE IF EXISTS Attendance CASCADE;
DROP TABLE IF EXISTS Payments CASCADE;
DROP TABLE IF EXISTS Enrollments CASCADE;
DROP TABLE IF EXISTS Classes CASCADE;
DROP TABLE IF EXISTS Students CASCADE;
DROP TABLE IF EXISTS Instructors CASCADE;
DROP TABLE IF EXISTS DanceStyles CASCADE;

-- ========================================
-- TABLA: DanceStyles (Estilos de Danza)
-- ========================================
CREATE TABLE DanceStyles (
    style_id SERIAL PRIMARY KEY,
    style_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT
);

-- ========================================
-- TABLA: Instructors (Instructores)
-- ========================================
CREATE TABLE Instructors (
    instructor_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone_number VARCHAR(20),
    email VARCHAR(100) UNIQUE,
    specialty VARCHAR(50),
    hire_date DATE DEFAULT CURRENT_DATE
);

-- ========================================
-- TABLA: Students (Estudiantes)
-- ========================================
CREATE TABLE Students (
    student_id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    date_of_birth DATE,
    gender VARCHAR(10),
    address VARCHAR(100),
    phone_number VARCHAR(20),
    email VARCHAR(100) UNIQUE,
    enrollment_date DATE DEFAULT CURRENT_DATE,
    medical_conditions TEXT
);

-- ========================================
-- TABLA: Classes (Clases)
-- ========================================
CREATE TABLE Classes (
    class_id SERIAL PRIMARY KEY,
    style_id INT,
    instructor_id INT,
    class_name VARCHAR(100) NOT NULL,
    schedule_day VARCHAR(15) NOT NULL,
    schedule_time TIME NOT NULL,
    duration_minutes INT NOT NULL,
    max_capacity INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    price_per_month DECIMAL(8,2) NOT NULL,
    
    -- 🔑 RELACIONES SEGURAS - Si eliminas instructor o estilo, NO elimina la clase
    FOREIGN KEY (style_id) REFERENCES DanceStyles(style_id) ON DELETE SET NULL,
    FOREIGN KEY (instructor_id) REFERENCES Instructors(instructor_id) ON DELETE SET NULL
);

-- ========================================
-- TABLA: Enrollments (Inscripciones)
-- ========================================
CREATE TABLE Enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INT,
    class_id INT,
    enrollment_date DATE DEFAULT CURRENT_DATE,
    status VARCHAR(20) DEFAULT 'Activo',
    
    -- 🔑 RELACIONES SEGURAS - Si eliminas estudiante o clase, NO elimina inscripción
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE SET NULL,
    FOREIGN KEY (class_id) REFERENCES Classes(class_id) ON DELETE SET NULL
);

-- ========================================
-- TABLA: Payments (Pagos)
-- ========================================
CREATE TABLE Payments (
    payment_id SERIAL PRIMARY KEY,
    student_id INT,
    amount DECIMAL(8,2) NOT NULL,
    payment_date DATE DEFAULT CURRENT_DATE,
    payment_method VARCHAR(50),
    payment_month VARCHAR(20),
    status VARCHAR(20) DEFAULT 'Pagado',
    
    -- 🔑 RELACIÓN SEGURA - Si eliminas estudiante, NO elimina sus pagos
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE SET NULL
);

-- ========================================
-- TABLA: Attendance (Asistencia)
-- ========================================
CREATE TABLE Attendance (
    attendance_id SERIAL PRIMARY KEY,
    student_id INT,
    class_id INT,
    attendance_date DATE NOT NULL,
    status VARCHAR(15) NOT NULL,
    
    -- 🔑 RELACIONES SEGURAS - Si eliminas estudiante o clase, NO elimina asistencia
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE SET NULL,
    FOREIGN KEY (class_id) REFERENCES Classes(class_id) ON DELETE SET NULL
);


CREATE TABLE ReporteSimple (
    id SERIAL PRIMARY KEY,
    nombre_clase VARCHAR(100),
    instructor VARCHAR(100),
    dia_semana VARCHAR(15),
    estudiantes_inscritos INTEGER DEFAULT 0,
    capacidad_maxima INTEGER DEFAULT 0,
    porcentaje_ocupacion DECIMAL(5,2) DEFAULT 0.00,
    ingresos_mensuales DECIMAL(10,2) DEFAULT 0.00,
    estado VARCHAR(20), -- 'LLENA', 'DISPONIBLE', 'VACIA'
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- ========================================
-- ÍNDICES BÁSICOS PARA RENDIMIENTO
-- ========================================

-- ========================================
-- INSERTAR DATOS DE EJEMPLO (SIN IDs ESPECÍFICOS)
-- ========================================

-- Estilos de danza
INSERT INTO DanceStyles (style_name, description) VALUES
('Ballet Clásico', 'Danza escénica con movimientos precisos y elegantes'),
('Hip Hop', 'Estilo de danza urbano caracterizado por movimientos enérgicos'),
('Salsa', 'Baile de pareja caribeño con pasos rápidos y giros complejos'),
('Danza Contemporánea', 'Forma de danza expresiva que combina elementos modernos'),
('Jazz Lírico', 'Fusión de jazz y ballet con énfasis en la emoción'),
('Claqué', 'Estilo de danza percusiva con zapatos especiales'),
('Danza del Vientre', 'Danza de Oriente Medio con movimientos fluidos'),
('Bachata', 'Baile sensual de República Dominicana'),
('K-Pop Dance', 'Coreografías energéticas de música pop coreana'),
('Flamenco', 'Danza española expresiva con zapateo y palmas'),
('Breakdance', 'Estilo atlético de hip hop con movimientos de suelo'),
('Danza Africana', 'Diversos estilos de danza africana'),
('Zumba', 'Programa de fitness que combina ritmos latinos'),
('Danza Folclórica Ecuatoriana', 'Bailes tradicionales de Ecuador'),
('Capoeira', 'Arte marcial afro-brasileño con elementos de danza');

-- Instructores
INSERT INTO Instructors (first_name, last_name, phone_number, email, specialty) VALUES
('Sofía', 'Rodríguez', '0991234567', 'sofia.rodriguez@email.com', 'Ballet Clásico'),
('Javier', 'Pérez', '0982345678', 'javier.perez@email.com', 'Hip Hop'),
('Mariana', 'Gómez', '0973456789', 'mariana.gomez@email.com', 'Salsa'),
('Luis', 'Fernández', '0964567890', 'luis.fernandez@email.com', 'Danza Contemporánea'),
('Ana', 'Martínez', '0955678901', 'ana.martinez@email.com', 'Jazz Lírico'),
('Pedro', 'Díaz', '0946789012', 'pedro.diaz@email.com', 'Claqué'),
('Laura', 'Sánchez', '0937890123', 'laura.sanchez@email.com', 'Danza del Vientre'),
('Carlos', 'Ruiz', '0928901234', 'carlos.ruiz@email.com', 'Bachata'),
('Valeria', 'Torres', '0919012345', 'valeria.torres@email.com', 'K-Pop Dance'),
('Andrés', 'Castro', '0900123456', 'andres.castro@email.com', 'Flamenco'),
('Gabriela', 'Morales', '0990234567', 'gabriela.morales@email.com', 'Breakdance'),
('Diego', 'Ortiz', '0981345678', 'diego.ortiz@email.com', 'Danza Africana'),
('Alejandra', 'Vargas', '0972456789', 'alejandra.vargas@email.com', 'Zumba'),
('Ricardo', 'Silva', '0963567890', 'ricardo.silva@email.com', 'Danza Folclórica Ecuatoriana'),
('Isabel', 'Herrera', '0954678901', 'isabel.herrera@email.com', 'Capoeira');

-- Estudiantes
INSERT INTO Students (first_name, last_name, date_of_birth, gender, address, phone_number, email, medical_conditions) VALUES
('Emilia', 'Cevallos', '2005-03-10', 'Femenino', 'Av. Siempre Viva 123, Quito', '0991112233', 'emilia.c@email.com', NULL),
('Daniel', 'Salazar', '2004-07-22', 'Masculino', 'Calle El Sol 456, Guayaquil', '0982223344', 'daniel.s@email.com', 'Asma leve'),
('Carolina', 'Benítez', '2006-01-15', 'Femenino', 'Conjunto Las Flores 789, Cuenca', '0973334455', 'carolina.b@email.com', NULL),
('Felipe', 'Guerrero', '2003-11-05', 'Masculino', 'Urb. Los Pinos 101, Manta', '0964445566', 'felipe.g@email.com', 'Alergia al polen'),
('Andrea', 'Vega', '2007-09-01', 'Femenino', 'Barrio Centenario 202, Ambato', '0955556677', 'andrea.v@email.com', NULL),
('Jorge', 'Paredes', '2002-04-18', 'Masculino', 'Av. Nacional 303, Loja', '0946667788', 'jorge.p@email.com', NULL),
('Natalia', 'Reyes', '2005-12-25', 'Femenino', 'Calle Nueva 404, Portoviejo', '0937778899', 'natalia.r@email.com', 'Dolor de rodilla ocasional'),
('Sebastián', 'Zambrano', '2006-06-30', 'Masculino', 'Av. Libertad 505, Machala', '0928889900', 'sebastian.z@email.com', NULL),
('Paula', 'Carrasco', '2004-02-14', 'Femenino', 'Conjunto Sol 606, Ibarra', '0919990011', 'paula.c@email.com', NULL),
('Miguel', 'Mendoza', '2003-08-08', 'Masculino', 'Urb. Vista Hermosa 707, Riobamba', '0900001122', 'miguel.m@email.com', 'Problemas de espalda (leves)'),
('Daniela', 'Luna', '2007-05-20', 'Femenino', 'Barrio Sur 808, Esmeraldas', '0991112234', 'daniela.l@email.com', NULL),
('Juan', 'Vázquez', '2002-10-12', 'Masculino', 'Av. Principal 909, Durán', '0982223345', 'juan.v@email.com', NULL),
('Sofía', 'Tapia', '2005-01-03', 'Femenino', 'Calle Céntrica 1010, Quevedo', '0973334456', 'sofia.t@email.com', NULL),
('David', 'Montenegro', '2004-04-29', 'Masculino', 'Urb. El Bosque 1111, Latacunga', '0964445567', 'david.m@email.com', NULL),
('Camila', 'Rojas', '2006-09-19', 'Femenino', 'Barrio Norte 1212, Santo Domingo', '0955556678', 'camila.r@email.com', NULL);

-- Clases (usando los IDs que PostgreSQL asignó automáticamente)
INSERT INTO Classes (style_id, instructor_id, class_name, schedule_day, schedule_time, duration_minutes, max_capacity, start_date, end_date, price_per_month) VALUES
(1, 1, 'Ballet Principiantes Lunes', 'Lunes', '17:00:00', 60, 15, '2024-09-02', '2025-06-30', 50.00),
(2, 2, 'Hip Hop Avanzado Martes', 'Martes', '18:30:00', 90, 12, '2024-09-03', '2025-06-30', 65.00),
(3, 3, 'Salsa Intermedio Miércoles', 'Miércoles', '19:00:00', 75, 18, '2024-09-04', '2025-06-30', 55.00),
(4, 4, 'Contemporánea Expresión Jueves', 'Jueves', '16:00:00', 90, 10, '2024-09-05', '2025-06-30', 70.00),
(5, 5, 'Jazz Lírico Viernes', 'Viernes', '17:30:00', 60, 15, '2024-09-06', '2025-06-30', 50.00),
(6, 6, 'Claqué Ritmos Sábado', 'Sábado', '10:00:00', 75, 10, '2024-09-07', '2025-06-30', 60.00),
(7, 7, 'Danza del Vientre Nivel I Lunes', 'Lunes', '19:00:00', 60, 12, '2024-09-02', '2025-06-30', 50.00),
(8, 8, 'Bachata Parejas Martes', 'Martes', '20:00:00', 90, 16, '2024-09-03', '2025-06-30', 60.00),
(9, 9, 'K-Pop Coreografía Miércoles', 'Miércoles', '17:00:00', 75, 14, '2024-09-04', '2025-06-30', 65.00),
(10, 10, 'Flamenco Básico Jueves', 'Jueves', '18:30:00', 90, 8, '2024-09-05', '2025-06-30', 75.00),
(2, 2, 'Hip Hop Fundamentos Jueves', 'Jueves', '17:00:00', 60, 15, '2024-09-05', '2025-06-30', 50.00),
(1, 1, 'Ballet Intermedio Miércoles', 'Miércoles', '18:00:00', 75, 12, '2024-09-04', '2025-06-30', 60.00),
(3, 3, 'Salsa Rueda de Casino Viernes', 'Viernes', '20:00:00', 90, 20, '2024-09-06', '2025-06-30', 70.00),
(13, 13, 'Zumba Fiesta Martes', 'Martes', '10:00:00', 60, 25, '2024-09-03', '2025-06-30', 45.00),
(15, 15, 'Capoeira Movimiento Lunes', 'Lunes', '18:00:00', 90, 10, '2024-09-02', '2025-06-30', 70.00);

-- Inscripciones
INSERT INTO Enrollments (student_id, class_id, enrollment_date, status) VALUES
(1, 1, '2024-08-20', 'Activo'),
(2, 2, '2024-08-21', 'Activo'),
(3, 3, '2024-08-22', 'Activo'),
(4, 4, '2024-08-23', 'Activo'),
(5, 5, '2024-08-24', 'Activo'),
(6, 6, '2024-08-25', 'Activo'),
(7, 7, '2024-08-26', 'Activo'),
(8, 8, '2024-08-27', 'Activo'),
(9, 9, '2024-08-28', 'Activo'),
(10, 10, '2024-08-29', 'Activo'),
(1, 12, '2024-08-20', 'Activo'),
(2, 11, '2024-08-21', 'Activo'),
(3, 13, '2024-08-22', 'Activo'),
(11, 1, '2024-08-25', 'Activo'),
(12, 2, '2024-08-26', 'Activo');

-- Pagos
INSERT INTO Payments (student_id, amount, payment_date, payment_method, payment_month, status) VALUES
(1, 50.00, '2024-09-01', 'Tarjeta de Crédito', 'Septiembre 2024', 'Pagado'),
(2, 65.00, '2024-09-01', 'Transferencia Bancaria', 'Septiembre 2024', 'Pagado'),
(3, 55.00, '2024-09-02', 'Efectivo', 'Septiembre 2024', 'Pagado'),
(4, 70.00, '2024-09-03', 'Tarjeta de Crédito', 'Septiembre 2024', 'Pagado'),
(5, 50.00, '2024-09-03', 'PayPal', 'Septiembre 2024', 'Pagado'),
(6, 60.00, '2024-09-04', 'Transferencia Bancaria', 'Septiembre 2024', 'Pagado'),
(7, 50.00, '2024-09-05', 'Efectivo', 'Septiembre 2024', 'Pagado'),
(8, 60.00, '2024-09-05', 'Tarjeta de Crédito', 'Septiembre 2024', 'Pagado'),
(9, 65.00, '2024-09-06', 'PayPal', 'Septiembre 2024', 'Pagado'),
(10, 75.00, '2024-09-06', 'Transferencia Bancaria', 'Septiembre 2024', 'Pagado');




CREATE INDEX idx_students_email ON Students(email);
CREATE INDEX idx_instructors_email ON Instructors(email);
CREATE INDEX idx_classes_style ON Classes(style_id);
CREATE INDEX idx_classes_instructor ON Classes(instructor_id);
CREATE INDEX idx_enrollments_student ON Enrollments(student_id);
CREATE INDEX idx_enrollments_class ON Enrollments(class_id);
CREATE INDEX idx_payments_student ON Payments(student_id);
CREATE INDEX idx_payments_date ON Payments(payment_date);

-- ========================================
-- EJEMPLOS DE ELIMINACIÓN SEGURA
-- ========================================

-- 🔍 DEMOSTRACIÓN: Qué pasa cuando eliminas registros

SELECT 'DEMOSTRACIÓN DE ELIMINACIÓN SEGURA:' as demo;

-- Crear un instructor de prueba
INSERT INTO Instructors (first_name, last_name, email, specialty) 
VALUES ('Instructor', 'Prueba', 'prueba@test.com', 'Test');

-- Crear una clase con ese instructor
INSERT INTO Classes (style_id, instructor_id, class_name, schedule_day, schedule_time, duration_minutes, max_capacity, start_date, end_date, price_per_month)
VALUES (1, (SELECT instructor_id FROM Instructors WHERE email = 'prueba@test.com'), 'Clase Prueba', 'Lunes', '10:00:00', 60, 10, '2024-01-01', '2024-12-31', 50.00);

-- Mostrar la clase antes de eliminar el instructor
SELECT 'ANTES de eliminar instructor:' as estado;
SELECT class_name, instructor_id FROM Classes WHERE class_name = 'Clase Prueba';

-- Eliminar el instructor
DELETE FROM Instructors WHERE email = 'prueba@test.com';

-- Mostrar la clase después de eliminar el instructor
SELECT 'DESPUÉS de eliminar instructor:' as estado;
SELECT class_name, instructor_id FROM Classes WHERE class_name = 'Clase Prueba';
-- instructor_id será NULL, pero la clase sigue existiendo

-- Limpiar la demostración
DELETE FROM Classes WHERE class_name = 'Clase Prueba';

-- ========================================
-- RESULTADO FINAL
-- ========================================
SELECT '✅ ESQUEMA SIMPLE Y SEGURO CREADO' as resultado;
SELECT '🎯 Características:' as info;
SELECT '  - IDs automáticos con SERIAL' as feature;
SELECT '  - Tablas normales y simples' as feature;
SELECT '  - Relaciones con ON DELETE SET NULL' as feature;
SELECT '  - Puedes eliminar sin afectar otros datos' as feature;
SELECT '  - Los IDs se asignan automáticamente' as feature;

SELECT 'Total de registros creados:' as resumen;
SELECT 'Estilos de danza: ' || COUNT(*) as total FROM DanceStyles;
SELECT 'Instructores: ' || COUNT(*) as total FROM Instructors;
SELECT 'Estudiantes: ' || COUNT(*) as total FROM Students;
SELECT 'Clases: ' || COUNT(*) as total FROM Classes;
SELECT 'Inscripciones: ' || COUNT(*) as total FROM Enrollments;
SELECT 'Pagos: ' || COUNT(*) as total FROM Payments;



select * from Students;


-- PASO 1: Verificar si la tabla existe
SELECT EXISTS (
    SELECT FROM information_schema.tables 
    WHERE table_name = 'reportesimple'
);


-- PASO 3: Crear función simple
CREATE OR REPLACE FUNCTION actualizar_reporte_simple()
RETURNS void AS $$
BEGIN
    -- Limpiar tabla
    DELETE FROM ReporteSimple;
    
    -- Insertar datos actualizados
    INSERT INTO ReporteSimple (
        nombre_clase, instructor, dia_semana, estudiantes_inscritos,
        capacidad_maxima, porcentaje_ocupacion, ingresos_mensuales, estado
    )
    SELECT 
        c.class_name,
        COALESCE(CONCAT(i.first_name, ' ', i.last_name), 'Sin Instructor'),
        c.schedule_day,
        COUNT(e.student_id),
        c.max_capacity,
        ROUND((COUNT(e.student_id)::DECIMAL / c.max_capacity) * 100, 2),
        (COUNT(e.student_id) * c.price_per_month),
        CASE 
            WHEN COUNT(e.student_id) = c.max_capacity THEN 'LLENA'
            WHEN COUNT(e.student_id) > 0 THEN 'DISPONIBLE'
            ELSE 'VACIA'
        END
    FROM Classes c
    LEFT JOIN Instructors i ON c.instructor_id = i.instructor_id
    LEFT JOIN Enrollments e ON c.class_id = e.class_id AND e.status = 'Activo'
    GROUP BY c.class_id, c.class_name, i.first_name, i.last_name,
             c.schedule_day, c.max_capacity, c.price_per_month
    ORDER BY COUNT(e.student_id) DESC;
END;
$$ LANGUAGE plpgsql;

-- PASO 4: Ejecutar la función para generar datos
SELECT actualizar_reporte_simple();
select * from Students

-- PASO 5: Verificar que se crearon los datos
SELECT COUNT(*) as total_registros FROM ReporteSimple;