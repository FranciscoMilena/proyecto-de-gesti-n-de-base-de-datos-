import streamlit as st
from config import get_connection

def obtener_estilos_danza():
    """Obtiene todos los estilos de danza disponibles"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT style_id, style_name FROM DanceStyles ORDER BY style_name;")
                return cursor.fetchall()
        except Exception as e:
            st.error(f"Error obteniendo estilos de danza: {e}")
            return []
        finally:
            conn.close()
    return []

def obtener_valores_unicos(tabla, columna):
    """Obtiene valores únicos de una columna para filtros"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                query = f"SELECT DISTINCT {columna} FROM {tabla} WHERE {columna} IS NOT NULL ORDER BY {columna};"
                cursor.execute(query)
                return [row[0] for row in cursor.fetchall()]
        except Exception as e:
            st.error(f"Error obteniendo valores únicos: {e}")
            return []
        finally:
            conn.close()
    return []

def obtener_totales_por_tipo(tipo_reporte, filtros=None):
    """Obtiene totales con filtros específicos por tipo de reporte"""
    from datos.estudiantes_crud import contar_estudiantes
    from datos.instructores_crud import contar_instructores
    from datos.clases_crud import contar_clases
    from datos.inscripciones_crud import contar_inscripciones
    from datos.pagos_crud import contar_pagos
    
    filtros = filtros or {}
    
    if tipo_reporte == "Estudiantes":
        return contar_estudiantes(
            busqueda=filtros.get("busqueda", ""),
            genero=filtros.get("genero", "")
        )
    elif tipo_reporte == "Instructores":
        return contar_instructores(
            busqueda=filtros.get("busqueda", ""),
            especialidad=filtros.get("especialidad", "")
        )
    elif tipo_reporte == "Inscripciones":
        return contar_inscripciones(
            busqueda=filtros.get("busqueda", ""),
            estado=filtros.get("estado", "")
        )
    elif tipo_reporte == "Pagos":
        return contar_pagos(
            busqueda=filtros.get("busqueda", ""),
            metodo=filtros.get("metodo", ""),
            mes=filtros.get("mes", "")
        )
    elif tipo_reporte == "Clases":
        return contar_clases(
            busqueda=filtros.get("busqueda", ""),
            estilo=filtros.get("estilo", ""),
            instructor=filtros.get("instructor", "")
        )
    return 0

def eliminar_estilo_danza(style_id):
    """Elimina un estilo de danza de la base de datos"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Verificar si el estilo existe
                cursor.execute("SELECT style_name FROM DanceStyles WHERE style_id = %s", (style_id,))
                estilo = cursor.fetchone()
                
                if not estilo:
                    return False, "Estilo de danza no encontrado"
                
                # Verificar si tiene clases asociadas
                cursor.execute("SELECT COUNT(*) FROM Classes WHERE style_id = %s", (style_id,))
                clases_count = cursor.fetchone()[0]
                
                # Eliminar el estilo (las clases quedarán con style_id = NULL)
                cursor.execute("DELETE FROM DanceStyles WHERE style_id = %s", (style_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    mensaje = f"Estilo '{estilo[0]}' eliminado exitosamente"
                    if clases_count > 0:
                        mensaje += f" ({clases_count} clases afectadas)"
                    return True, mensaje
                else:
                    return False, "No se pudo eliminar el estilo"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar estilo de danza: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"