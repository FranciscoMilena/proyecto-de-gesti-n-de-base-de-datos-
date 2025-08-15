import streamlit as st
import pandas as pd
from datos.estudiantes_crud import obtener_estudiantes
from datos.generales_crud import obtener_valores_unicos

def mostrar_buscador_estudiantes():
    """Interfaz gráfica para buscar estudiantes con filtros aplicados en BD."""
    
    st.title("🔍 Búsqueda de Estudiantes")
    st.markdown("---")
    
    # --- Componentes de Búsqueda ---
    with st.expander("🔍 Filtros de Búsqueda", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            busqueda_texto = st.text_input("Buscar por nombre o email:")
            
        with col2:
            # Obtener géneros únicos directamente de la BD
            generos = obtener_valores_unicos("Students", "gender")
            genero_filtro = st.selectbox("Género:", ["Todos"] + generos)
    
    # --- Aplicar Filtros DIRECTAMENTE EN LA BD ---
    estudiantes = obtener_estudiantes(
        busqueda=busqueda_texto,
        genero=genero_filtro if genero_filtro != "Todos" else ""
    )
    
    if not estudiantes:
        # Datos simulados si no hay conexión a BD o no hay resultados
        if not busqueda_texto and genero_filtro == "Todos":
            estudiantes = [
                (1, "Emilia", "Cevallos", "2005-03-10", "Femenino", "Av. Siempre Viva 123, Quito", "0991112233", "emilia.c@email.com", "2024-01-01", None),
                (2, "Daniel", "Salazar", "2004-07-22", "Masculino", "Calle El Sol 456, Guayaquil", "0982223344", "daniel.s@email.com", "2024-01-05", "Asma leve"),
                (3, "Carolina", "Benítez", "2006-01-15", "Femenino", "Conjunto Las Flores 789, Cuenca", "0973334455", "carolina.b@email.com", "2024-02-01", None),
            ]
            st.warning("⚠️ Mostrando datos simulados. Conecta tu base de datos.")
        else:
            st.info("No se encontraron estudiantes con los criterios especificados.")
            return
    
    # --- Mostrar Resultados ---
    st.markdown(f"### Resultados de Búsqueda ({len(estudiantes)} encontrados)")
    
    if estudiantes:
        # Convertir tuplas a diccionarios para mejor visualización
        datos_estudiantes = []
        for est in estudiantes:
            datos_estudiantes.append({
                "ID": est[0],
                "Nombre": f"{est[1]} {est[2]}",
                "Email": est[7],
                "Teléfono": est[6] if est[6] else "N/A",
                "Género": est[4] if est[4] else "N/A",
                "Fecha Nac.": est[3] if est[3] else "N/A"
            })
        
        # Convertir a DataFrame para mejor visualización
        df_estudiantes = pd.DataFrame(datos_estudiantes)
        
        # Mostrar tabla con configuración personalizada
        st.dataframe(
            df_estudiantes[["ID", "Nombre", "Email", "Teléfono", "Género"]], 
            hide_index=True,
            use_container_width=True,
            column_config={
                "ID": st.column_config.NumberColumn("ID", width="small"),
                "Nombre": st.column_config.TextColumn("Nombre", width="medium"),
                "Email": st.column_config.TextColumn("Email", width="medium"),
                "Teléfono": st.column_config.TextColumn("Teléfono", width="medium"),
                "Género": st.column_config.TextColumn("Género", width="small")
            }
        )
        
        # --- Acciones rápidas ---
        st.markdown("### Acciones Rápidas")
        estudiante_seleccionado = st.selectbox(
            "Seleccionar estudiante para ver detalles:",
            [""] + [f"{datos['Nombre']} (ID: {datos['ID']})" for datos in datos_estudiantes]
        )
        
        if estudiante_seleccionado:
            # Extraer ID del estudiante seleccionado
            est_id = int(estudiante_seleccionado.split("ID: ")[1].split(")")[0])
            estudiante_detalle = next((est for est in datos_estudiantes if est["ID"] == est_id), None)
            
            if estudiante_detalle:
                with st.expander("📋 Detalles del Estudiante", expanded=True):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**ID:** {estudiante_detalle['ID']}")
                        st.write(f"**Nombre:** {estudiante_detalle['Nombre']}")
                        st.write(f"**Email:** {estudiante_detalle['Email']}")
                    with col2:
                        st.write(f"**Teléfono:** {estudiante_detalle['Teléfono']}")
                        st.write(f"**Género:** {estudiante_detalle['Género']}")
                        st.write(f"**Fecha Nac.:** {estudiante_detalle['Fecha Nac.']}")
    
    st.caption("ℹ️ Los filtros se aplican directamente en la base de datos PostgreSQL para mejor rendimiento.")