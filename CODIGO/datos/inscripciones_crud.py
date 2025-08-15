import streamlit as st
from config import get_connection

def obtener_inscripciones(busqueda="", estado="", limite=None, offset=0):
    """Obtiene inscripciones con filtros usando la vista 'Inscripciones_Detalle'."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                params = []
                query = "SELECT * FROM Inscripciones_Detalle WHERE 1=1"
                
                if busqueda:
                    query += " AND LOWER(student_name) LIKE %s"
                    params.append(f"%{busqueda.lower()}%")
                
                if estado and estado != "Todos":
                    query += " AND status = %s"
                    params.append(estado)
                
                query += " ORDER BY enrollment_date DESC"
                
                if limite:
                    query += " LIMIT %s OFFSET %s"
                    params.extend([limite, offset])
                
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            st.error(f"Error obteniendo inscripciones: {e}")
            return []
        finally:
            conn.close()
    return []

def contar_inscripciones(busqueda="", estado=""):
    """Cuenta inscripciones con filtros usando la vista 'Inscripciones_Detalle'."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                params = []
                query = "SELECT COUNT(*) FROM Inscripciones_Detalle WHERE 1=1"
                
                if busqueda:
                    query += " AND LOWER(student_name) LIKE %s"
                    params.append(f"%{busqueda.lower()}%")
                
                if estado and estado != "Todos":
                    query += " AND status = %s"
                    params.append(estado)
                
                cursor.execute(query, params)
                return cursor.fetchone()[0]
        except Exception as e:
            st.error(f"Error contando inscripciones: {e}")
            return 0
        finally:
            conn.close()
    return 0

def obtener_inscripcion_por_id(enrollment_id):
    """Obtiene una inscripción específica por ID usando la vista 'Inscripciones_Detalle'."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Ahora usa la vista directamente para obtener todos los detalles
                cursor.execute("SELECT * FROM Inscripciones_Detalle WHERE enrollment_id = %s", (enrollment_id,))
                return cursor.fetchone()
        except Exception as e:
            st.error(f"Error obteniendo inscripción: {e}")
            return None
        finally:
            conn.close()
    return None

def insertar_inscripcion(student_id, class_id):
    """Inserta una nueva inscripción."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO Enrollments (student_id, class_id, enrollment_date, status)
                    VALUES (%s, %s, CURRENT_DATE, 'Activo')
                """, (student_id, class_id))
                conn.commit()
                return True, "Inscripción registrada exitosamente."
        except Exception as e:
            conn.rollback()
            return False, f"Error al insertar inscripción: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def actualizar_inscripcion(enrollment_id, student_id, class_id, status):
    """Actualiza una inscripción."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE Enrollments 
                    SET student_id = %s, class_id = %s, status = %s
                    WHERE enrollment_id = %s
                """, (student_id, class_id, status, enrollment_id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, f"Inscripción actualizada exitosamente"
                else:
                    return False, "No se encontró la inscripción"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al actualizar inscripción: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_inscripcion(enrollment_id):
    """Elimina una inscripción de la base de datos."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM Enrollments WHERE enrollment_id = %s", (enrollment_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, "Inscripción eliminada exitosamente."
                else:
                    return False, "No se pudo eliminar la inscripción"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar inscripción: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_inscripciones_masivo(enrollment_ids):
    """Elimina múltiples inscripciones de una vez."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                placeholders = ','.join(['%s'] * len(enrollment_ids))
                cursor.execute(f"DELETE FROM Enrollments WHERE enrollment_id IN ({placeholders})", enrollment_ids)
                eliminadas = cursor.rowcount
                conn.commit()
                return True, f"{eliminadas} inscripciones eliminadas exitosamente"
        except Exception as e:
            conn.rollback()
            return False, f"Error en eliminación masiva: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_inscripciones_por_estado(status):
    """Elimina todas las inscripciones de un estado específico."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM Enrollments WHERE status = %s", (status,))
                count = cursor.fetchone()[0]
                if count == 0:
                    return False, f"No se encontraron inscripciones con estado '{status}'"
                cursor.execute("DELETE FROM Enrollments WHERE status = %s", (status,))
                conn.commit()
                return True, f"{count} inscripciones con estado '{status}' eliminadas exitosamente"
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar inscripciones por estado: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"