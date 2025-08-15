import psycopg2
import streamlit as st

DB_CONFIG = {
    "dbname": "academia_3m",
    "user": "postgres",
    "password": "123456",
    "host": "localhost",
    "port": "5432"
}

def get_connection():
    try:
        # 👇 Desactiva SSL si el servidor no lo soporta
        conn = psycopg2.connect(**DB_CONFIG, sslmode='disable')
        return conn
    except psycopg2.OperationalError as e:
        st.error(f"❌ Error de conexión a PostgreSQL: {e}")
        st.info("🔧 Verifica que:")
        st.info("1. PostgreSQL esté ejecutándose")
        st.info("2. Las credenciales sean correctas")
        st.info("3. La base de datos 'academia_3m' exista")
        return None
    except Exception as e:
        st.error(f"❌ Error inesperado: {e}")
        return None

def test_connection():
    """Función para probar la conexión"""
    conn = get_connection()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT version();")
                version = cursor.fetchone()
                st.success(f"✅ Conexión exitosa a PostgreSQL: {version[0]}")
                return True
        except Exception as e:
            st.error(f"❌ Error ejecutando consulta: {e}")
            return False
        finally:
            conn.close()
    return False
