import streamlit as st
from datetime import datetime, time
from datos.clases_crud import (obtener_clases, insertar_clase, eliminar_clase, obtener_dependencias_clase,
                              eliminar_clases_masivo, obtener_clase_por_id, actualizar_clase)
from datos.instructores_crud import obtener_instructores
from datos.generales_crud import obtener_estilos_danza, obtener_valores_unicos
from config import get_connection

def mostrar_clases():
    st.title("💃 Clases de Danza - Academia 3M")
    st.markdown("---")

    # --- Formulario para agregar ---
    with st.expander("➕ Agregar Nueva Clase", expanded=False):
        with st.form(key="form_clase"):
            
            # Campos del formulario
            col1, col2 = st.columns(2)
            with col1:
                class_name = st.text_input("Nombre de la Clase*", placeholder="Ej: Ballet Principiantes Lunes")
                
                # Obtener estilos de danza
                estilos = obtener_estilos_danza()
                if estilos:
                    opciones_estilos = {estilo[1]: estilo[0] for estilo in estilos}
                    estilo_seleccionado = st.selectbox("Estilo de Danza*", [""] + list(opciones_estilos.keys()))
                else:
                    st.warning("No hay estilos de danza registrados.")
                    estilo_seleccionado = ""
                    opciones_estilos = {}
                
                schedule_day = st.selectbox("Día de la Semana*", ["", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"])
                schedule_time = st.time_input("Hora de Inicio*")
                duration_minutes = st.number_input("Duración (minutos)", min_value=30, max_value=180, value=60)
            
            with col2:
                # Obtener instructores para el selectbox
                instructores = obtener_instructores()
                if instructores:
                    opciones_inst = {f"{inst[1]} {inst[2]} - {inst[5]}": inst[0] for inst in instructores}
                    instructor_seleccionado = st.selectbox("Instructor*", [""] + list(opciones_inst.keys()))
                else:
                    st.warning("No hay instructores registrados. Agrega instructores primero.")
                    instructor_seleccionado = ""
                    opciones_inst = {}
                
                max_capacity = st.number_input("Cupo Máximo", min_value=1, max_value=50, value=15)
                start_date = st.date_input("Fecha de Inicio*")
                end_date = st.date_input("Fecha de Fin*")
                price_per_month = st.number_input("Precio Mensual ($)", min_value=0.0, value=50.0, format="%.2f")
            
            # Botón de envío
            submitted = st.form_submit_button("Guardar Clase")
            if submitted:
                if not class_name or not estilo_seleccionado or not instructor_seleccionado or not schedule_day:
                    st.error("¡Los campos con * son obligatorios!")
                elif start_date >= end_date:
                    st.error("La fecha de fin debe ser posterior a la fecha de inicio!")
                else:
                    style_id = opciones_estilos[estilo_seleccionado]
                    instructor_id = opciones_inst[instructor_seleccionado]
                    
                    if insertar_clase(style_id, instructor_id, class_name, schedule_day, schedule_time, 
                                    duration_minutes, max_capacity, start_date, end_date, price_per_month):
                        st.success(f"✅ Clase '{class_name}' agregada exitosamente.")
                        st.rerun()
                    else:
                        st.error("Error al guardar la clase.")

    # --- Filtros de búsqueda ---
    st.markdown("### Filtros de Búsqueda")
    
    with st.expander("🔍 Filtrar Clases", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            busqueda = st.text_input("Buscar por nombre de clase:", key="busqueda_clases")
            # Obtener estilos únicos directamente de la BD
            estilos_filtro = obtener_valores_unicos("DanceStyles", "style_name")
            estilo_filtro = st.selectbox("Filtrar por estilo:", ["Todos"] + estilos_filtro, key="estilo_filtro")
            
        with col2:
            # Obtener instructores únicos directamente de la BD
            try:
                conn = get_connection()
                if conn:
                    with conn.cursor() as cursor:
                        cursor.execute("SELECT DISTINCT CONCAT(first_name, ' ', last_name) FROM Instructors ORDER BY 1")
                        instructores_filtro = [row[0] for row in cursor.fetchall()]
                    conn.close()
                else:
                    instructores_filtro = []
            except:
                instructores_filtro = []
            
            instructor_filtro = st.selectbox("Filtrar por instructor:", ["Todos"] + instructores_filtro, key="instructor_filtro")

    # --- Tabla de Clases CON ELIMINACIÓN Y EDICIÓN ---
    st.markdown("### Listado de Clases")
    
    # Aplicar filtros directamente en la base de datos
    clases = obtener_clases(
        busqueda=busqueda,
        estilo=estilo_filtro if estilo_filtro != "Todos" else "",
        instructor=instructor_filtro if instructor_filtro != "Todos" else ""
    )
    
    if not clases:
        # Mostrar datos simulados solo si no hay filtros aplicados
        if not busqueda and estilo_filtro == "Todos" and instructor_filtro == "Todos":
            clases = [
                (1, "Ballet Principiantes Lunes", "Ballet Clásico", "Lunes", "17:00:00", 60, 15, "Sofía Rodríguez", 50.00, "2024-09-02", "2025-06-30"),
                (2, "Hip Hop Avanzado Martes", "Hip Hop", "Martes", "18:30:00", 90, 12, "Javier Pérez", 65.00, "2024-09-03", "2025-06-30"),
                (3, "Salsa Intermedio Miércoles", "Salsa", "Miércoles", "19:00:00", 75, 18, "Mariana Gómez", 55.00, "2024-09-04", "2025-06-30"),
            ]
            st.warning("⚠️ Mostrando datos simulados. Conecta tu base de datos.")
        else:
            st.info("No se encontraron clases con los criterios especificados.")
            st.caption("ℹ️ Intenta cambiar los filtros de búsqueda.")
            return
    
    # Mostrar información de resultados
    if busqueda or estilo_filtro != "Todos" or instructor_filtro != "Todos":
        st.info(f"📊 Encontradas: {len(clases)} clases")
    
    # --- SELECCIÓN MÚLTIPLE PARA ELIMINACIÓN MASIVA ---
    if clases:
        if "clases_seleccionadas" not in st.session_state:
            st.session_state.clases_seleccionadas = []
        
        st.markdown("#### Seleccionar clases para acciones masivas:")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Seleccionar Todas"):
                st.session_state.clases_seleccionadas = [clase[0] for clase in clases]
                st.rerun()
        with col2:
            if st.button("Deseleccionar Todas"):
                st.session_state.clases_seleccionadas = []
                st.rerun()
        with col3:
            if st.button("🗑️ Eliminar Seleccionadas", type="primary"):
                if st.session_state.clases_seleccionadas:
                    st.session_state.mostrar_confirmacion_masiva_clases = True
                else:
                    st.warning("No hay clases seleccionadas")
        
        st.markdown("---")
        
        # --- TABLA CON BOTONES DE ACCIÓN ---
        for clase in clases:
            col1, col2, col3, col4, col5, col6, col7 = st.columns([0.5, 2, 1.5, 1, 1, 1, 1])
            
            with col1:
                # Checkbox para selección múltiple
                if st.checkbox("", key=f"select_clase_{clase[0]}", value=clase[0] in st.session_state.clases_seleccionadas):
                    if clase[0] not in st.session_state.clases_seleccionadas:
                        st.session_state.clases_seleccionadas.append(clase[0])
                else:
                    if clase[0] in st.session_state.clases_seleccionadas:
                        st.session_state.clases_seleccionadas.remove(clase[0])
            
            with col2:
                st.write(f"**{clase[1]}**")
                st.caption(f"🎭 {clase[2]}")
            
            with col3:
                st.write(f"👨‍🏫 {clase[7]}")
                st.caption(f"📅 {clase[3]} - {clase[4]}")
            
            with col4:
                st.write(f"⏰ {clase[5]} min")
                st.caption(f"👥 {clase[6]} personas")
            
            with col5:
                st.metric("Precio", f"${clase[8]:.2f}")
            
            with col6:
                if st.button("✏️", key=f"edit_clase_{clase[0]}", help="Editar clase"):
                    st.session_state[f"editar_clase_{clase[0]}"] = True
                    st.rerun()
            
            with col7:
                if st.button("🗑️", key=f"delete_clase_{clase[0]}", help="Eliminar clase"):
                    st.session_state[f"confirmar_eliminar_clase_{clase[0]}"] = True
                    st.rerun()
        
        # --- FORMULARIOS DE EDICIÓN ---
        for clase in clases:
            if st.session_state.get(f"editar_clase_{clase[0]}", False):
                st.markdown("---")
                st.markdown(f"### ✏️ Editar Clase: {clase[1]}")
                
                # Obtener datos completos de la clase
                clase_completa = obtener_clase_por_id(clase[0])
                
                if clase_completa:
                    with st.form(key=f"form_editar_clase_{clase[0]}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            new_class_name = st.text_input("Nombre de la Clase*", value=clase_completa[3])
                            
                            # Estilos
                            estilos = obtener_estilos_danza()
                            opciones_estilos = {estilo[1]: estilo[0] for estilo in estilos}
                            estilo_actual_idx = 0
                            if clase_completa[11]:  # style_name
                                try:
                                    estilo_actual_idx = list(opciones_estilos.keys()).index(clase_completa[11])
                                except:
                                    estilo_actual_idx = 0
                            
                            new_estilo = st.selectbox("Estilo de Danza*", list(opciones_estilos.keys()), index=estilo_actual_idx, key=f"edit_estilo_{clase[0]}")
                            
                            new_schedule_day = st.selectbox("Día de la Semana*", 
                                                          ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
                                                          index=["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"].index(clase_completa[4]) if clase_completa[4] in ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"] else 0,
                                                          key=f"edit_day_{clase[0]}")
                            
                            # Convertir string time a objeto time
                            hora_actual = time(17, 0)  # Default
                            if clase_completa[5]:  # schedule_time
                                if isinstance(clase_completa[5], str):
                                    try:
                                        hora_parts = clase_completa[5].split(':')
                                        hora_actual = time(int(hora_parts[0]), int(hora_parts[1]))
                                    except:
                                        hora_actual = time(17, 0)
                                else:
                                    hora_actual = clase_completa[5]
                            
                            new_schedule_time = st.time_input("Hora de Inicio*", value=hora_actual, key=f"edit_time_{clase[0]}")
                            new_duration = st.number_input("Duración (minutos)", min_value=30, max_value=180, value=int(clase_completa[6]) if clase_completa[6] else 60, key=f"edit_duration_{clase[0]}")
                        
                        with col2:
                            # Instructores
                            instructores = obtener_instructores()
                            opciones_inst = {f"{inst[1]} {inst[2]} - {inst[5]}": inst[0] for inst in instructores}
                            instructor_actual_idx = 0
                            if clase_completa[12]:  # instructor_name
                                for i, (key, value) in enumerate(opciones_inst.items()):
                                    if value == clase_completa[2]:  # instructor_id
                                        instructor_actual_idx = i
                                        break
                            
                            new_instructor = st.selectbox("Instructor*", list(opciones_inst.keys()), index=instructor_actual_idx, key=f"edit_instructor_{clase[0]}")
                            
                            new_capacity = st.number_input("Cupo Máximo", min_value=1, max_value=50, value=int(clase_completa[7]) if clase_completa[7] else 15, key=f"edit_capacity_{clase[0]}")
                            new_start_date = st.date_input("Fecha de Inicio*", value=clase_completa[8] if clase_completa[8] else datetime.now().date(), key=f"edit_start_{clase[0]}")
                            new_end_date = st.date_input("Fecha de Fin*", value=clase_completa[9] if clase_completa[9] else datetime.now().date(), key=f"edit_end_{clase[0]}")
                            new_price = st.number_input("Precio Mensual ($)", min_value=0.0, value=float(clase_completa[10]) if clase_completa[10] else 50.0, format="%.2f", key=f"edit_price_{clase[0]}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("💾 Guardar Cambios"):
                                if not new_class_name or not new_estilo or not new_instructor or not new_schedule_day:
                                    st.error("¡Los campos con * son obligatorios!")
                                elif new_start_date >= new_end_date:
                                    st.error("La fecha de fin debe ser posterior a la fecha de inicio!")
                                else:
                                    new_style_id = opciones_estilos[new_estilo]
                                    new_instructor_id = opciones_inst[new_instructor]
                                    
                                    exito, mensaje = actualizar_clase(
                                        clase[0], new_style_id, new_instructor_id, new_class_name,
                                        new_schedule_day, new_schedule_time, new_duration, new_capacity,
                                        new_start_date, new_end_date, new_price
                                    )
                                    
                                    if exito:
                                        st.success(mensaje)
                                        del st.session_state[f"editar_clase_{clase[0]}"]
                                        st.rerun()
                                    else:
                                        st.error(mensaje)
                        
                        with col2:
                            if st.form_submit_button("❌ Cancelar"):
                                del st.session_state[f"editar_clase_{clase[0]}"]
                                st.rerun()
        
        # --- CONFIRMACIONES DE ELIMINACIÓN INDIVIDUAL ---
        for clase in clases:
            if st.session_state.get(f"confirmar_eliminar_clase_{clase[0]}", False):
                st.markdown("---")
                st.warning(f"⚠️ **¿Eliminar clase '{clase[1]}'?**")
                
                # Mostrar dependencias
                dependencias = obtener_dependencias_clase(clase[0])
                if dependencias.get('inscripciones', 0) > 0:
                    st.info(f"📋 **Inscripciones afectadas:** {dependencias['inscripciones']} inscripciones quedarán sin clase asignada")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Confirmar Eliminación", key=f"confirm_delete_clase_{clase[0]}", type="primary"):
                        exito, mensaje = eliminar_clase(clase[0])
                        if exito:
                            st.success(mensaje)
                            del st.session_state[f"confirmar_eliminar_clase_{clase[0]}"]
                            st.rerun()
                        else:
                            st.error(mensaje)
                
                with col2:
                    if st.button("❌ Cancelar", key=f"cancel_delete_clase_{clase[0]}"):
                        del st.session_state[f"confirmar_eliminar_clase_{clase[0]}"]
                        st.rerun()
        
        # --- CONFIRMACIÓN DE ELIMINACIÓN MASIVA ---
        if st.session_state.get("mostrar_confirmacion_masiva_clases", False):
            st.markdown("---")
            st.error(f"⚠️ **¿Eliminar {len(st.session_state.clases_seleccionadas)} clases seleccionadas?**")
            st.warning("Esta acción no se puede deshacer")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Confirmar Eliminación Masiva", type="primary", key="confirm_masiva_clases"):
                    exito, mensaje = eliminar_clases_masivo(st.session_state.clases_seleccionadas)
                    if exito:
                        st.success(mensaje)
                        st.session_state.clases_seleccionadas = []
                        del st.session_state["mostrar_confirmacion_masiva_clases"]
                        st.rerun()
                    else:
                        st.error(mensaje)
            
            with col2:
                if st.button("❌ Cancelar Eliminación Masiva", key="cancel_masiva_clases"):
                    del st.session_state["mostrar_confirmacion_masiva_clases"]
                    st.rerun()
        
        # --- Acciones adicionales ---
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Exportar Resultados", key="export_clases"):
                import pandas as pd
                datos_clases = []
                for clase in clases:
                    datos_clases.append({
                        "ID": clase[0],
                        "Nombre": clase[1],
                        "Estilo": clase[2],
                        "Día": clase[3],
                        "Hora": str(clase[4]) if clase[4] else "N/A",
                        "Duración": f"{clase[5]} min" if clase[5] else "N/A",
                        "Cupo": clase[6],
                        "Instructor": clase[7],
                        "Precio": f"${clase[8]:.2f}" if clase[8] else "N/A"
                    })
                
                df = pd.DataFrame(datos_clases)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Descargar CSV",
                    data=csv,
                    file_name="clases_filtradas.csv",
                    mime="text/csv",
                    key="download_clases"
                )
        
        with col2:
            if st.button("🔄 Limpiar Filtros", key="clear_clases"):
                st.rerun()
        
        with col3:
            if st.button("🧹 Limpiar Selección", key="clear_selection_clases"):
                st.session_state.clases_seleccionadas = []
                st.rerun()
    
    st.caption("ℹ️ Los cambios se aplican directamente en la base de datos PostgreSQL.")