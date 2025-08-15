import streamlit as st
import psycopg2
from config import DB_CONFIG

def autenticar_db(usuario, contraseña):
    """
    Intenta conectarse a la base de datos con las credenciales dadas.
    Si tiene éxito, las credenciales son válidas y retorna el rol.
    """
    try:
        # Intentar conectar con las credenciales del usuario
        conn = psycopg2.connect(
            dbname=DB_CONFIG["dbname"],
            user=usuario,
            password=contraseña,
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"]
        )
        conn.close()
        # Si la conexión es exitosa, el usuario y la contraseña son válidos
        return usuario
    except psycopg2.OperationalError as e:
        # Error de conexión, las credenciales son incorrectas
        return None

def mostrar_login():
    """Interfaz gráfica del login para Academia 3M."""
    
    with st.container():
        st.title("Academia de Danza 3M 💃")
        st.subheader("Inicio de Sesión 🔐")
        
        usuario = st.text_input("Usuario", placeholder="admin_principal o invitado_acceso")
        contraseña = st.text_input("Contraseña", type="password")
        
        if st.button("Ingresar", type="primary"):
            rol_obtenido = autenticar_db(usuario, contraseña)
            if rol_obtenido:
                st.session_state.autenticado = True
                st.session_state.rol = rol_obtenido # <-- Guardamos el rol en la sesión
                st.success(f"¡Bienvenido a Academia 3M, {usuario}!")
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos")