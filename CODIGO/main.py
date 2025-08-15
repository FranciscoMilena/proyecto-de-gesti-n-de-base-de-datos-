import streamlit as st
from auth import mostrar_login
from vistas.estudiantes import mostrar_estudiantes
from vistas.instructores import mostrar_instructores
from vistas.clases import mostrar_clases
from vistas.Inscripciones import mostrar_inscripciones
from vistas.pagos import mostrar_pagos
from vistas.dashboard import mostrar_dash
from vistas.paginacion import mostrar_buscador_con_paginacion
from vistas.search import mostrar_buscador_estudiantes

# Importar el reporte simple
try:
    from vistas.reportes import mostrar_reportes
    REPORTES_DISPONIBLES = True
except ImportError:
    try:
        from reportes import mostrar_reportes
        REPORTES_DISPONIBLES = True
    except ImportError:
        REPORTES_DISPONIBLES = False

# Configurar la página
st.set_page_config(
    page_title="Academia 3M",
    page_icon="💃",
    layout="wide"
)

def main():
    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False
    if "pagina_actual" not in st.session_state:
        st.session_state.pagina_actual = "Dashboard"
    if "rol" not in st.session_state: # <-- Nuevo estado para el rol
        st.session_state.rol = None

    if st.session_state.autenticado:
        with st.sidebar:
            st.title("Academia 3M 💃🕺")
            
            # Crear la lista de opciones basada en el rol del usuario
            rol = st.session_state.rol
            opciones_menu = ["Dashboard"]

            if rol == "admin_principal":
                # El administrador ve todo
                opciones_menu.extend([
                    "Estudiantes", 
                    "Instructores", 
                    "Clases", 
                    "Inscripciones", 
                    "Pagos", 
                    "Búsqueda", 
                    "Reportes"
                ])
                if REPORTES_DISPONIBLES:
                    opciones_menu.append("📊 Reporte Simple")
            elif rol == "invitado_acceso":
                # El invitado solo ve las opciones de solo lectura
                opciones_menu.extend(["Estudiantes", "Clases", "Inscripciones"])
                if REPORTES_DISPONIBLES:
                    opciones_menu.append("📊 Reporte Simple")
            
            st.selectbox(
                "Selecciona una vista",
                opciones_menu,
                key="pagina_seleccionada"
            )
            
            if st.button("Cerrar sesión"):
                st.session_state.clear() # <-- Limpiamos toda la sesión
                st.rerun()

        if st.session_state.pagina_seleccionada != st.session_state.pagina_actual:
            st.session_state.pagina_actual = st.session_state.pagina_seleccionada
            st.rerun()

    if not st.session_state.autenticado:
        mostrar_login()
    else:
        if st.session_state.pagina_actual == "Dashboard":
            mostrar_dash()
        elif st.session_state.pagina_actual == "Estudiantes":
            mostrar_estudiantes() 
        elif st.session_state.pagina_actual == "Instructores":
            mostrar_instructores()
        elif st.session_state.pagina_actual == "Clases":
            mostrar_clases()
        elif st.session_state.pagina_actual == "Inscripciones":
            mostrar_inscripciones()
        elif st.session_state.pagina_actual == "Pagos":
            mostrar_pagos()
        elif st.session_state.pagina_actual == "Búsqueda":
            mostrar_buscador_estudiantes()
        elif st.session_state.pagina_actual == "Reportes":
            mostrar_buscador_con_paginacion()
        elif st.session_state.pagina_actual == "📊 Reporte Simple" and REPORTES_DISPONIBLES:
            mostrar_reportes()

if __name__ == "__main__":
    main()