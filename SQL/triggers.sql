--Triggers
--1.Este trigger se ejecuta antes de insertar un nuevo pago en la tabla Payments. 
--Su función es validar que no se 
--registre un pago duplicado para el mismo estudiante en el mismo mes.
CREATE OR REPLACE FUNCTION validar_pago_unico_por_mes()
RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM Payments
        WHERE student_id = NEW.student_id AND payment_month = NEW.payment_month
    ) THEN
        RAISE EXCEPTION 'Ya existe un pago para el estudiante con ID % en el mes de %.', NEW.student_id, NEW.payment_month;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_validar_pago_unico
BEFORE INSERT ON Payments
FOR EACH ROW
EXECUTE FUNCTION validar_pago_unico_por_mes();

--2. Este trigger se activa después de actualizar un pago en la tabla Payments. 
--Si el estado de un pago se cambia a 'Pagado', el trigger actualiza automáticamente 
--el estado de la inscripción del estudiante a 'Activo' en la tabla Enrollments.

CREATE OR REPLACE FUNCTION actualizar_inscripcion_por_pago()
RETURNS TRIGGER AS $$
BEGIN
    -- Se activa si el estado del pago cambia a 'Pagado'
    IF NEW.status = 'Pagado' AND OLD.status IS DISTINCT FROM NEW.status THEN
        UPDATE Enrollments
        SET status = 'Activo'
        WHERE student_id = NEW.student_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_actualizar_inscripcion_por_pago
AFTER UPDATE ON Payments
FOR EACH ROW
EXECUTE FUNCTION actualizar_inscripcion_por_pago();

--3. ste trigger se ejecuta después de eliminar un pago de la tabla Payments. 
--Comprueba si el estudiante tiene otros pagos. 
--Si el pago eliminado era el último, el trigger actualiza el estado
--de la inscripción del estudiante a 'Inactivo' para reflejar que no hay pagos activos.
CREATE OR REPLACE FUNCTION verificar_estado_despues_de_eliminar_pago()
RETURNS TRIGGER AS $$
BEGIN
    -- Si no existen otros pagos para el estudiante, marca su inscripción como 'Inactivo'
    IF NOT EXISTS (
        SELECT 1 FROM Payments
        WHERE student_id = OLD.student_id
    ) THEN
        UPDATE Enrollments
        SET status = 'Inactivo'
        WHERE student_id = OLD.student_id;
    END IF;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_verificar_estado_despues_de_eliminar
AFTER DELETE ON Payments
FOR EACH ROW
EXECUTE FUNCTION verificar_estado_despues_de_eliminar_pago();

--4Este trigger previene que un estudiante se inscriba más de una vez en 
--la misma clase. Se ejecuta antes de
--insertar un nuevo registro en la tabla Enrollments para garantizar la unicidad.

CREATE OR REPLACE FUNCTION prevenir_inscripcion_duplicada()
RETURNS TRIGGER AS $$
BEGIN
    -- Verifica si ya existe una inscripción activa para el mismo estudiante y clase
    IF EXISTS (
        SELECT 1 FROM Enrollments
        WHERE student_id = NEW.student_id AND class_id = NEW.class_id AND status = 'Activo'
    ) THEN
        RAISE EXCEPTION 'El estudiante ya está inscrito en esta clase.';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE TRIGGER trg_prevenir_inscripcion_duplicada
BEFORE INSERT ON Enrollments
FOR EACH ROW
EXECUTE FUNCTION prevenir_inscripcion_duplicada();
