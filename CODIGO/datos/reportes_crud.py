import streamlit as st
from config import get_connection

def actualizar_reporte_simple():
    """Actualiza el reporte simple usando un procedimiento almacenado."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Llama al procedimiento almacenado
                cursor.execute("CALL actualizar_reporte_simple()")
                conn.commit()
                return True, "Reporte actualizado exitosamente"
        except Exception as e:
            st.error(f"Error actualizando reporte: {e}")
            return False, str(e)
        finally:
            conn.close()
    return False, "Error de conexión"

def obtener_reporte_simple():
    """Obtiene los datos del reporte simple usando un procedimiento almacenado."""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Llama al procedimiento almacenado y obtiene el resultado
                cursor.execute("SELECT * FROM obtener_reporte_completo()")
                return cursor.fetchall()
        except Exception as e:
            st.error(f"Error obteniendo reporte: {e}")
            return []
        finally:
            conn.close()
    return []

def obtener_resumen_rapido():
    """Obtiene un resumen rápido del reporte"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_clases,
                        SUM(estudiantes_inscritos) as total_estudiantes,
                        SUM(ingresos_mensuales) as total_ingresos,
                        AVG(porcentaje_ocupacion) as promedio_ocupacion,
                        COUNT(CASE WHEN estado = 'LLENA' THEN 1 END) as clases_llenas,
                        COUNT(CASE WHEN estado = 'VACIA' THEN 1 END) as clases_vacias
                    FROM ReporteSimple
                """)
                return cursor.fetchone()
        except Exception as e:
            st.error(f"Error obteniendo resumen: {e}")
            return None
        finally:
            conn.close()
    return None