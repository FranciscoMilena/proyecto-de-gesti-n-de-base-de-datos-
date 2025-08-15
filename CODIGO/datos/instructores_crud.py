import streamlit as st
from config import get_connection

def obtener_instructores(busqueda="", especialidad="", limite=None, offset=0):
    """Obtiene instructores con filtros aplicados en BD"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                query = """
                    SELECT instructor_id, first_name, last_name, phone_number, 
                           email, specialty, hire_date
                    FROM Instructors 
                    WHERE 1=1
                """
                params = []
                
                if busqueda:
                    query += " AND (LOWER(first_name) LIKE %s OR LOWER(last_name) LIKE %s OR LOWER(email) LIKE %s)"
                    busqueda_param = f"%{busqueda.lower()}%"
                    params.extend([busqueda_param, busqueda_param, busqueda_param])
                
                if especialidad and especialidad != "Todas":
                    query += " AND specialty = %s"
                    params.append(especialidad)
                
                query += " ORDER BY instructor_id"
                
                if limite:
                    query += " LIMIT %s OFFSET %s"
                    params.extend([limite, offset])
                
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            st.error(f"Error obteniendo instructores: {e}")
            return []
        finally:
            conn.close()
    return []

def contar_instructores(busqueda="", especialidad=""):
    """Cuenta el total de instructores con filtros"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                query = "SELECT COUNT(*) FROM Instructors WHERE 1=1"
                params = []
                
                if busqueda:
                    query += " AND (LOWER(first_name) LIKE %s OR LOWER(last_name) LIKE %s OR LOWER(email) LIKE %s)"
                    busqueda_param = f"%{busqueda.lower()}%"
                    params.extend([busqueda_param, busqueda_param, busqueda_param])
                
                if especialidad and especialidad != "Todas":
                    query += " AND specialty = %s"
                    params.append(especialidad)
                
                cursor.execute(query, params)
                return cursor.fetchone()[0]
        except Exception as e:
            st.error(f"Error contando instructores: {e}")
            return 0
        finally:
            conn.close()
    return 0

def insertar_instructor(first_name, last_name, phone_number, email, specialty):
    """Inserta un nuevo instructor en la base de datos"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO Instructors (first_name, last_name, phone_number, email, specialty, hire_date)
                    VALUES (%s, %s, %s, %s, %s, CURRENT_DATE)
                """, (first_name, last_name, phone_number, email, specialty))
                conn.commit()
                return True
        except Exception as e:
            st.error(f"Error al insertar instructor: {e}")
            return False
        finally:
            conn.close()
    return False

import streamlit as st
from config import get_connection

def actualizar_instructor(instructor_id, first_name, last_name, phone_number, email, specialty):
    """Actualiza un instructor usando un procedimiento almacenado."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Llama al procedimiento almacenado
                cursor.execute("CALL actualizar_datos_instructor(%s, %s, %s, %s, %s, %s)",
                               (first_name, last_name, phone_number, email, specialty, instructor_id))
                conn.commit()
                return True, "Instructor actualizado exitosamente"
        except Exception as e:
            conn.rollback()
            return False, f"Error al actualizar instructor: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

import streamlit as st
from config import get_connection

def eliminar_instructor(instructor_id):
    """Elimina un instructor usando un procedimiento almacenado."""
    conn = get_connection()
    if conn:
        instructor_id = 4
        try:
            with conn.cursor() as cursor:
                # Llama al procedimiento almacenado
                cursor.execute("CALL eliminar_instructor_por_id(%s)", (instructor_id,))
                conn.commit()
                return True, "Instructor eliminado exitosamente."
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar instructor: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"


def eliminar_instructores_masivo(instructor_ids):
    """Elimina múltiples instructores de una vez"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Crear placeholders para la consulta IN
                placeholders = ','.join(['%s'] * len(instructor_ids))
                
                # Eliminar instructores
                cursor.execute(f"DELETE FROM Instructors WHERE instructor_id IN ({placeholders})", instructor_ids)
                eliminados = cursor.rowcount
                
                conn.commit()
                return True, f"{eliminados} instructores eliminados exitosamente"
                
        except Exception as e:
            conn.rollback()
            return False, f"Error en eliminación masiva: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def obtener_instructor_por_id(instructor_id):
    """Obtiene un instructor específico por ID"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT instructor_id, first_name, last_name, phone_number, 
                           email, specialty, hire_date
                    FROM Instructors WHERE instructor_id = %s
                """, (instructor_id,))
                return cursor.fetchone()
        except Exception as e:
            st.error(f"Error obteniendo instructor: {e}")
            return None
        finally:
            conn.close()
    return None

def obtener_dependencias_instructor(instructor_id):
    """Obtiene información sobre las dependencias de un instructor antes de eliminarlo"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                dependencias = {}
                
                # Clases
                cursor.execute("SELECT COUNT(*) FROM Classes WHERE instructor_id = %s", (instructor_id,))
                dependencias['clases'] = cursor.fetchone()[0]
                
                return dependencias
        except Exception as e:
            st.error(f"Error obteniendo dependencias: {e}")
            return {}
        finally:
            conn.close()
    return {}