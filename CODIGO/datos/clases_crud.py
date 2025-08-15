import streamlit as st
from config import get_connection

def obtener_clases(busqueda="", estilo="", instructor="", limite=None, offset=0):
    """Obtiene clases con filtros aplicados en BD"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                query = """
                    SELECT c.class_id, c.class_name, ds.style_name, c.schedule_day, 
                           c.schedule_time, c.duration_minutes, c.max_capacity,
                           CONCAT(i.first_name, ' ', i.last_name) as instructor_name,
                           c.price_per_month, c.start_date, c.end_date
                    FROM Classes c
                    LEFT JOIN DanceStyles ds ON c.style_id = ds.style_id
                    LEFT JOIN Instructors i ON c.instructor_id = i.instructor_id
                    WHERE 1=1
                """
                params = []
                
                if busqueda:
                    query += " AND LOWER(c.class_name) LIKE %s"
                    params.append(f"%{busqueda.lower()}%")
                
                if estilo and estilo != "Todos":
                    query += " AND ds.style_name = %s"
                    params.append(estilo)
                
                if instructor and instructor != "Todos":
                    query += " AND CONCAT(i.first_name, ' ', i.last_name) = %s"
                    params.append(instructor)
                
                query += " ORDER BY c.class_id"
                
                if limite:
                    query += " LIMIT %s OFFSET %s"
                    params.extend([limite, offset])
                
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            st.error(f"Error obteniendo clases: {e}")
            return []
        finally:
            conn.close()
    return []

def contar_clases(busqueda="", estilo="", instructor=""):
    """Cuenta clases con filtros"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                query = """
                    SELECT COUNT(*)
                    FROM Classes c
                    LEFT JOIN DanceStyles ds ON c.style_id = ds.style_id
                    LEFT JOIN Instructors i ON c.instructor_id = i.instructor_id
                    WHERE 1=1
                """
                params = []
                
                if busqueda:
                    query += " AND LOWER(c.class_name) LIKE %s"
                    params.append(f"%{busqueda.lower()}%")
                
                if estilo and estilo != "Todos":
                    query += " AND ds.style_name = %s"
                    params.append(estilo)
                
                if instructor and instructor != "Todos":
                    query += " AND CONCAT(i.first_name, ' ', i.last_name) = %s"
                    params.append(instructor)
                
                cursor.execute(query, params)
                return cursor.fetchone()[0]
        except Exception as e:
            st.error(f"Error contando clases: {e}")
            return 0
        finally:
            conn.close()
    return 0

def insertar_clase(style_id, instructor_id, class_name, schedule_day, schedule_time, duration_minutes, max_capacity, start_date, end_date, price_per_month):
    """Inserta una nueva clase en la base de datos"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO Classes (style_id, instructor_id, class_name, schedule_day, 
                                       schedule_time, duration_minutes, max_capacity, start_date, 
                                       end_date, price_per_month)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (style_id, instructor_id, class_name, schedule_day, schedule_time, 
                      duration_minutes, max_capacity, start_date, end_date, price_per_month))
                conn.commit()
                return True
        except Exception as e:
            st.error(f"Error al insertar clase: {e}")
            return False
        finally:
            conn.close()
    return False

def actualizar_clase(class_id, style_id, instructor_id, class_name, schedule_day, schedule_time, duration_minutes, max_capacity, start_date, end_date, price_per_month):
    """Actualiza una clase en la base de datos"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE Classes 
                    SET style_id = %s, instructor_id = %s, class_name = %s, schedule_day = %s,
                        schedule_time = %s, duration_minutes = %s, max_capacity = %s, 
                        start_date = %s, end_date = %s, price_per_month = %s
                    WHERE class_id = %s
                """, (style_id, instructor_id, class_name, schedule_day, schedule_time, 
                      duration_minutes, max_capacity, start_date, end_date, price_per_month, class_id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, f"Clase actualizada exitosamente"
                else:
                    return False, "No se encontró la clase"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al actualizar clase: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_clase(class_id):
    """Elimina una clase de la base de datos"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Verificar si la clase existe
                cursor.execute("SELECT class_name FROM Classes WHERE class_id = %s", (class_id,))
                clase = cursor.fetchone()
                
                if not clase:
                    return False, "Clase no encontrada"
                
                # Verificar si tiene inscripciones
                cursor.execute("SELECT COUNT(*) FROM Enrollments WHERE class_id = %s", (class_id,))
                inscripciones_count = cursor.fetchone()[0]
                
                # Eliminar la clase (las inscripciones quedarán con class_id = NULL)
                cursor.execute("DELETE FROM Classes WHERE class_id = %s", (class_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    mensaje = f"Clase '{clase[0]}' eliminada exitosamente"
                    if inscripciones_count > 0:
                        mensaje += f" ({inscripciones_count} inscripciones afectadas)"
                    return True, mensaje
                else:
                    return False, "No se pudo eliminar la clase"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar clase: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_clases_masivo(class_ids):
    """Elimina múltiples clases de una vez"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Crear placeholders para la consulta IN
                placeholders = ','.join(['%s'] * len(class_ids))
                
                # Eliminar clases
                cursor.execute(f"DELETE FROM Classes WHERE class_id IN ({placeholders})", class_ids)
                eliminadas = cursor.rowcount
                
                conn.commit()
                return True, f"{eliminadas} clases eliminadas exitosamente"
                
        except Exception as e:
            conn.rollback()
            return False, f"Error en eliminación masiva: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def obtener_clase_por_id(class_id):
    """Obtiene una clase específica por ID"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT c.class_id, c.style_id, c.instructor_id, c.class_name, 
                           c.schedule_day, c.schedule_time, c.duration_minutes, c.max_capacity,
                           c.start_date, c.end_date, c.price_per_month,
                           ds.style_name, CONCAT(i.first_name, ' ', i.last_name) as instructor_name
                    FROM Classes c
                    LEFT JOIN DanceStyles ds ON c.style_id = ds.style_id
                    LEFT JOIN Instructors i ON c.instructor_id = i.instructor_id
                    WHERE c.class_id = %s
                """, (class_id,))
                return cursor.fetchone()
        except Exception as e:
            st.error(f"Error obteniendo clase: {e}")
            return None
        finally:
            conn.close()
    return None

def obtener_dependencias_clase(class_id):
    """Obtiene información sobre las dependencias de una clase antes de eliminarla"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                dependencias = {}
                
                # Inscripciones
                cursor.execute("SELECT COUNT(*) FROM Enrollments WHERE class_id = %s", (class_id,))
                dependencias['inscripciones'] = cursor.fetchone()[0]
                
                return dependencias
        except Exception as e:
            st.error(f"Error obteniendo dependencias: {e}")
            return {}
        finally:
            conn.close()
    return {}