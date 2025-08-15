import streamlit as st
from config import get_connection

# =======================================================
# FUNCIONES QUE LLAMAN A LA BASE DE DATOS
# =======================================================

def obtener_estudiantes(busqueda="", genero="", limite=None, offset=0):
    """
    Obtiene estudiantes con filtros y paginación llamando a una función de la base de datos.
    """
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                busqueda_param = busqueda.lower() if busqueda else None
                genero_param = genero if genero and genero != "Todos" else None
                limite_param = limite if limite else None
                offset_param = offset if offset else 0
                
                cursor.execute(
                    "SELECT * FROM obtener_estudiantes_func(%s, %s, %s, %s)",
                    (busqueda_param, genero_param, limite_param, offset_param)
                )
                return cursor.fetchall()
        except Exception as e:
            st.error(f"Error llamando a la función de BD: {e}")
            return []
        finally:
            conn.close()
    return []

def contar_estudiantes(busqueda="", genero=""):
    """
    Cuenta el total de estudiantes con filtros llamando a una función de la base de datos.
    """
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                busqueda_param = busqueda.lower() if busqueda else None
                genero_param = genero if genero and genero != "Todos" else None
                
                cursor.execute(
                    "SELECT contar_estudiantes_func(%s, %s)",
                    (busqueda_param, genero_param)
                )
                return cursor.fetchone()[0]
        except Exception as e:
            st.error(f"Error llamando a la función de BD: {e}")
            return 0
        finally:
            conn.close()
    return 0

def insertar_estudiante(first_name, last_name, date_of_birth, gender, address, phone_number, email, medical_conditions):
    """
    Inserta un nuevo estudiante llamando a una función de la base de datos.
    """
    conn = get_connection()
    if conn:
        medical_conditions = 'lalos'
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT insertar_estudiante_func(%s, %s, %s, %s, %s, %s, %s, %s)", 
                    (first_name, last_name, date_of_birth, gender, address, phone_number, email, medical_conditions)
                )
                conn.commit()
                return cursor.fetchone()[0]
        except Exception as e:
            st.error(f"Error al insertar estudiante: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    return False

def obtener_dependencias_estudiante(student_id):
    """
    Obtiene las dependencias de un estudiante llamando a una función de la base de datos.
    """
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM obtener_dependencias_estudiante_func(%s)", (student_id,))
                dependencias = cursor.fetchone()
                # 'asistencias' no está en la función de BD, se asume 0 para compatibilidad
                return {'inscripciones': dependencias[0], 'pagos': dependencias[1], 'asistencias': 0}
        except Exception as e:
            st.error(f"Error obteniendo dependencias: {e}")
            return {}
        finally:
            conn.close()
    return {}

# =======================================================
# FUNCIONES CON CONSULTAS SQL ORIGINALES (SIN MODIFICAR)
# =======================================================

def actualizar_estudiante(student_id, first_name, last_name, date_of_birth, gender, address, phone_number, email, medical_conditions):
    """Actualiza un estudiante en la base de datos"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE Students 
                    SET first_name = %s, last_name = %s, date_of_birth = %s, gender = %s,
                        address = %s, phone_number = %s, email = %s, medical_conditions = %s
                    WHERE student_id = %s
                """, (first_name, last_name, date_of_birth, gender, address, phone_number, email, medical_conditions, student_id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, f"Estudiante actualizado exitosamente"
                else:
                    return False, "No se encontró el estudiante"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al actualizar estudiante: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_estudiante(student_id):
    """Elimina un estudiante de la base de datos"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Verificar si el estudiante existe
                cursor.execute("SELECT first_name, last_name FROM Students WHERE student_id = %s", (student_id,))
                estudiante = cursor.fetchone()
                
                if not estudiante:
                    return False, "Estudiante no encontrado"
                
                # Eliminar el estudiante
                cursor.execute("DELETE FROM Students WHERE student_id = %s", (student_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, f"Estudiante {estudiante[0]} {estudiante[1]} eliminado exitosamente"
                else:
                    return False, "No se pudo eliminar el estudiante"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar estudiante: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_estudiantes_masivo(student_ids):
    """Elimina múltiples estudiantes de una vez"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Crear placeholders para la consulta IN
                placeholders = ','.join(['%s'] * len(student_ids))
                
                # Eliminar estudiantes
                cursor.execute(f"DELETE FROM Students WHERE student_id IN ({placeholders})", student_ids)
                eliminados = cursor.rowcount
                
                conn.commit()
                return True, f"{eliminados} estudiantes eliminados exitosamente"
                
        except Exception as e:
            conn.rollback()
            return False, f"Error en eliminación masiva: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def obtener_estudiante_por_id(student_id):
    """Obtiene un estudiante específico por ID"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT student_id, first_name, last_name, date_of_birth, gender, 
                           address, phone_number, email, enrollment_date, medical_conditions
                    FROM Students WHERE student_id = %s
                """, (student_id,))
                return cursor.fetchone()
        except Exception as e:
            st.error(f"Error obteniendo estudiante: {e}")
            return None
        finally:
            conn.close()
    return None