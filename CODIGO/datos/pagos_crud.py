import streamlit as st
from config import get_connection

def obtener_pagos(busqueda="", metodo="", mes="", limite=None, offset=0):
    """Obtiene pagos con filtros aplicados en BD"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                query = """
                    SELECT p.payment_id, CONCAT(s.first_name, ' ', s.last_name) as student_name,
                           p.amount, p.payment_date, p.payment_method, p.payment_month, p.status
                    FROM Payments p
                    LEFT JOIN Students s ON p.student_id = s.student_id
                    WHERE 1=1
                """
                params = []
                
                if busqueda:
                    query += " AND LOWER(CONCAT(s.first_name, ' ', s.last_name)) LIKE %s"
                    params.append(f"%{busqueda.lower()}%")
                
                if metodo and metodo != "Todos":
                    query += " AND p.payment_method = %s"
                    params.append(metodo)
                
                if mes and mes != "Todos":
                    query += " AND p.payment_month = %s"
                    params.append(mes)
                
                query += " ORDER BY p.payment_date DESC"
                
                if limite:
                    query += " LIMIT %s OFFSET %s"
                    params.extend([limite, offset])
                
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            st.error(f"Error obteniendo pagos: {e}")
            return []
        finally:
            conn.close()
    return []

def contar_pagos(busqueda="", metodo="", mes=""):
    """Cuenta pagos con filtros"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                query = """
                    SELECT COUNT(*)
                    FROM Payments p
                    LEFT JOIN Students s ON p.student_id = s.student_id
                    WHERE 1=1
                """
                params = []
                
                if busqueda:
                    query += " AND LOWER(CONCAT(s.first_name, ' ', s.last_name)) LIKE %s"
                    params.append(f"%{busqueda.lower()}%")
                
                if metodo and metodo != "Todos":
                    query += " AND p.payment_method = %s"
                    params.append(metodo)
                
                if mes and mes != "Todos":
                    query += " AND p.payment_month = %s"
                    params.append(mes)
                
                cursor.execute(query, params)
                return cursor.fetchone()[0]
        except Exception as e:
            st.error(f"Error contando pagos: {e}")
            return 0
        finally:
            conn.close()
    return 0



def insertar_pago(student_id, amount, payment_method, payment_month):
    """
    Inserta un nuevo pago. 
    
    El trigger 'trg_validar_pago_unico' se encargará de validar que el pago
    no sea duplicado para el mismo mes.
    """
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO Payments (student_id, amount, payment_date, payment_method, payment_month, status)
                    VALUES (%s, %s, CURRENT_DATE, %s, %s, 'Pagado')
                """, (student_id, amount, payment_method, payment_month))
                conn.commit()
                return True
        except Exception as e:
            st.error(f"Error al insertar pago: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    return False

import streamlit as st
from config import get_connection

def actualizar_pago(payment_id, student_id, amount, payment_method, payment_month, status):
    """
    Actualiza un pago.
    
    El trigger 'trg_actualizar_inscripcion_por_pago' se activará si el status
    cambia a 'Pagado' para actualizar la inscripción.
    """
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE Payments 
                    SET student_id = %s, amount = %s, payment_method = %s, payment_month = %s, status = %s
                    WHERE payment_id = %s
                """, (student_id, amount, payment_method, payment_month, status, payment_id))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, f"Pago actualizado exitosamente"
                else:
                    return False, "No se encontró el pago"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al actualizar pago: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

import streamlit as st
from config import get_connection

def eliminar_pago(payment_id):
    """
    Elimina un pago. 
    
    El trigger 'trg_verificar_estado_despues_de_eliminar' se encargará de
    actualizar la inscripción del estudiante si es necesario.
    """
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM Payments WHERE payment_id = %s", (payment_id,))
                
                if cursor.rowcount > 0:
                    conn.commit()
                    return True, "Pago eliminado exitosamente."
                else:
                    return False, "No se pudo eliminar el pago"
                    
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar pago: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def eliminar_pagos_por_mes(payment_month):
    """Elimina todos los pagos de un mes específico"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                # Contar pagos que se van a eliminar
                cursor.execute("SELECT COUNT(*) FROM Payments WHERE payment_month = %s", (payment_month,))
                count = cursor.fetchone()[0]
                
                if count == 0:
                    return False, f"No se encontraron pagos para {payment_month}"
                
                # Eliminar pagos del mes
                cursor.execute("DELETE FROM Payments WHERE payment_month = %s", (payment_month,))
                
                conn.commit()
                return True, f"{count} pagos de {payment_month} eliminados exitosamente"
                
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar pagos del mes: {str(e)}"
        finally:
            conn.close()
    return False, "Error de conexión a la base de datos"

def obtener_pago_por_id(payment_id):
    """Obtiene un pago específico por ID"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT p.payment_id, p.student_id, p.amount, p.payment_date, 
                           p.payment_method, p.payment_month, p.status,
                           CONCAT(s.first_name, ' ', s.last_name) as student_name
                    FROM Payments p
                    LEFT JOIN Students s ON p.student_id = s.student_id
                    WHERE p.payment_id = %s
                """, (payment_id,))
                return cursor.fetchone()
        except Exception as e:
            st.error(f"Error obteniendo pago: {e}")
            return None
        finally:
            conn.close()
    return None