import streamlit as st
from datos.instructores_crud import (obtener_instructores, insertar_instructor, eliminar_instructor, 
                                    obtener_dependencias_instructor, eliminar_instructores_masivo,
                                    obtener_instructor_por_id, actualizar_instructor)
from datos.generales_crud import obtener_valores_unicos

def mostrar_instructores():
    st.title("👨‍🏫 Instructores de Academia 3M")
    st.markdown("---")

    # --- Formulario para agregar ---
    with st.expander("➕ Agregar Nuevo Instructor", expanded=False):
        with st.form(key="form_instructor"):
            
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("Primer Nombre*", placeholder="Ej: Carlos")
                phone_number = st.text_input("Teléfono", placeholder="Ej: 0991234567")
            
            with col2:
                last_name = st.text_input("Apellido*", placeholder="Ej: Mendoza")
                email = st.text_input("Email*", placeholder="Ej: carlos@email.com")
            
            specialty = st.selectbox("Especialidad*", [
                "", "Ballet Clásico", "Hip Hop", "Salsa", "Danza Contemporánea", 
                "Jazz Lírico", "Claqué", "Danza del Vientre", "Bachata", 
                "K-Pop Dance", "Flamenco", "Breakdance", "Danza Africana", 
                "Zumba", "Danza Folclórica Ecuatoriana", "Capoeira"
            ])
            
            submitted = st.form_submit_button("Guardar Instructor")
            if submitted:
                if not first_name or not last_name or not email or not specialty:
                    st.error("¡Los campos con * son obligatorios!")
                else:
                    if insertar_instructor(first_name, last_name, phone_number, email, specialty):
                        st.success(f"✅ Instructor '{first_name} {last_name}' agregado exitosamente.")
                        st.rerun()
                    else:
                        st.error("Error al guardar el instructor.")

    # --- Filtros de búsqueda ---
    st.markdown("### Filtros de Búsqueda")
    
    with st.expander("🔍 Filtrar Instructores", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            busqueda = st.text_input("Buscar por nombre o email:", key="busqueda_instructores")
            
        with col2:
            especialidades = obtener_valores_unicos("Instructors", "specialty")
            especialidad_filtro = st.selectbox("Filtrar por especialidad:", ["Todas"] + especialidades, key="especialidad_filtro")

    # --- Tabla de Instructores CON ELIMINACIÓN Y EDICIÓN ---
    st.markdown("### Listado de Instructores")
    
    instructores = obtener_instructores(
        busqueda=busqueda,
        especialidad=especialidad_filtro if especialidad_filtro != "Todas" else ""
    )
    
    if not instructores:
        if not busqueda and especialidad_filtro == "Todas":
            instructores = [
                (1, "Sofía", "Rodríguez", "0991234567", "sofia.rodriguez@email.com", "Ballet Clásico", "2020-09-01"),
                (2, "Javier", "Pérez", "0982345678", "javier.perez@email.com", "Hip Hop", "2019-03-15"),
                (3, "Mariana", "Gómez", "0973456789", "mariana.gomez@email.com", "Salsa", "2021-01-10"),
            ]
            st.warning("⚠️ Mostrando datos simulados. Conecta tu base de datos.")
        else:
            st.info("No se encontraron instructores con los criterios especificados.")
            return
    
    if busqueda or especialidad_filtro != "Todas":
        st.info(f"📊 Encontrados: {len(instructores)} instructores")
    
    # --- SELECCIÓN MÚLTIPLE PARA ELIMINACIÓN MASIVA ---
    if instructores:
        if "instructores_seleccionados" not in st.session_state:
            st.session_state.instructores_seleccionados = []
        
        st.markdown("#### Seleccionar instructores para acciones masivas:")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Seleccionar Todos", key="select_all_instructores"):
                st.session_state.instructores_seleccionados = [inst[0] for inst in instructores]
                st.rerun()
        with col2:
            if st.button("Deseleccionar Todos", key="deselect_all_instructores"):
                st.session_state.instructores_seleccionados = []
                st.rerun()
        with col3:
            if st.button("🗑️ Eliminar Seleccionados", type="primary", key="delete_selected_instructores"):
                if st.session_state.instructores_seleccionados:
                    st.session_state.mostrar_confirmacion_masiva_instructores = True
                else:
                    st.warning("No hay instructores seleccionados")
        
        st.markdown("---")
        
        # --- TABLA CON BOTONES DE ACCIÓN ---
        for inst in instructores:
            col1, col2, col3, col4, col5, col6 = st.columns([0.5, 1, 2, 2, 1, 1])
            
            with col1:
                # Checkbox para selección múltiple
                if st.checkbox("", key=f"select_inst_{inst[0]}", value=inst[0] in st.session_state.instructores_seleccionados):
                    if inst[0] not in st.session_state.instructores_seleccionados:
                        st.session_state.instructores_seleccionados.append(inst[0])
                else:
                    if inst[0] in st.session_state.instructores_seleccionados:
                        st.session_state.instructores_seleccionados.remove(inst[0])
            
            with col2:
                st.write(f"**ID:** {inst[0]}")
            
            with col3:
                st.write(f"**{inst[1]} {inst[2]}**")
                st.caption(f"📧 {inst[4]}")
            
            with col4:
                st.write(f"🎭 {inst[5]}")
                st.caption(f"📱 {inst[3] if inst[3] else 'N/A'}")
            
            with col5:
                if st.button("✏️", key=f"edit_inst_{inst[0]}", help="Editar instructor"):
                    st.session_state[f"editar_instructor_{inst[0]}"] = True
                    st.rerun()
            
            with col6:
                if st.button("🗑️", key=f"delete_inst_{inst[0]}", help="Eliminar instructor"):
                    st.session_state[f"confirmar_eliminar_instructor_{inst[0]}"] = True
                    st.rerun()
        
        # --- FORMULARIOS DE EDICIÓN ---
        for inst in instructores:
            if st.session_state.get(f"editar_instructor_{inst[0]}", False):
                st.markdown("---")
                st.markdown(f"### ✏️ Editar Instructor: {inst[1]} {inst[2]}")
                
                # Obtener datos completos del instructor
                instructor_completo = obtener_instructor_por_id(inst[0])
                
                if instructor_completo:
                    with st.form(key=f"form_editar_instructor_{inst[0]}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            new_first_name = st.text_input("Primer Nombre*", value=instructor_completo[1], key=f"edit_ifname_{inst[0]}")
                            new_phone_number = st.text_input("Teléfono", value=instructor_completo[3] if instructor_completo[3] else "", key=f"edit_iphone_{inst[0]}")
                        
                        with col2:
                            new_last_name = st.text_input("Apellido*", value=instructor_completo[2], key=f"edit_ilname_{inst[0]}")
                            new_email = st.text_input("Email*", value=instructor_completo[4], key=f"edit_iemail_{inst[0]}")
                        
                        # Especialidad con índice correcto
                        especialidades_disponibles = [
                            "Ballet Clásico", "Hip Hop", "Salsa", "Danza Contemporánea", 
                            "Jazz Lírico", "Claqué", "Danza del Vientre", "Bachata", 
                            "K-Pop Dance", "Flamenco", "Breakdance", "Danza Africana", 
                            "Zumba", "Danza Folclórica Ecuatoriana", "Capoeira"
                        ]
                        especialidad_actual_idx = 0
                        if instructor_completo[5] in especialidades_disponibles:
                            especialidad_actual_idx = especialidades_disponibles.index(instructor_completo[5])
                        
                        new_specialty = st.selectbox("Especialidad*", especialidades_disponibles, index=especialidad_actual_idx, key=f"edit_ispecialty_{inst[0]}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("💾 Guardar Cambios"):
                                if not new_first_name or not new_last_name or not new_email or not new_specialty:
                                    st.error("¡Los campos con * son obligatorios!")
                                else:
                                    exito, mensaje = actualizar_instructor(
                                        inst[0], new_first_name, new_last_name, new_phone_number, new_email, new_specialty
                                    )
                                    
                                    if exito:
                                        st.success(mensaje)
                                        del st.session_state[f"editar_instructor_{inst[0]}"]
                                        st.rerun()
                                    else:
                                        st.error(mensaje)
                        
                        with col2:
                            if st.form_submit_button("❌ Cancelar"):
                                del st.session_state[f"editar_instructor_{inst[0]}"]
                                st.rerun()
        
        # --- CONFIRMACIONES DE ELIMINACIÓN INDIVIDUAL ---
        for inst in instructores:
            if st.session_state.get(f"confirmar_eliminar_instructor_{inst[0]}", False):
                st.markdown("---")
                st.warning(f"⚠️ **¿Eliminar instructor {inst[1]} {inst[2]}?**")
                
                # Mostrar dependencias
                dependencias = obtener_dependencias_instructor(inst[0])
                if dependencias.get('clases', 0) > 0:
                    st.info(f"📋 **Clases afectadas:** {dependencias['clases']} clases quedarán sin instructor asignado")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Confirmar Eliminación", key=f"confirm_delete_inst_{inst[0]}", type="primary"):
                        exito, mensaje = eliminar_instructor(inst[0])
                        if exito:
                            st.success(mensaje)
                            del st.session_state[f"confirmar_eliminar_instructor_{inst[0]}"]
                            st.rerun()
                        else:
                            st.error(mensaje)
                
                with col2:
                    if st.button("❌ Cancelar", key=f"cancel_delete_inst_{inst[0]}"):
                        del st.session_state[f"confirmar_eliminar_instructor_{inst[0]}"]
                        st.rerun()
        
        # --- CONFIRMACIÓN DE ELIMINACIÓN MASIVA ---
        if st.session_state.get("mostrar_confirmacion_masiva_instructores", False):
            st.markdown("---")
            st.error(f"⚠️ **¿Eliminar {len(st.session_state.instructores_seleccionados)} instructores seleccionados?**")
            st.warning("Esta acción no se puede deshacer")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Confirmar Eliminación Masiva", type="primary", key="confirm_masiva_instructores"):
                    exito, mensaje = eliminar_instructores_masivo(st.session_state.instructores_seleccionados)
                    if exito:
                        st.success(mensaje)
                        st.session_state.instructores_seleccionados = []
                        del st.session_state["mostrar_confirmacion_masiva_instructores"]
                        st.rerun()
                    else:
                        st.error(mensaje)
            
            with col2:
                if st.button("❌ Cancelar Eliminación Masiva", key="cancel_masiva_instructores"):
                    del st.session_state["mostrar_confirmacion_masiva_instructores"]
                    st.rerun()
        
        # --- Acciones adicionales ---
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Exportar Resultados", key="export_instructores"):
                import pandas as pd
                datos_instructores = [{
                    "ID": inst[0],
                    "Nombre": f"{inst[1]} {inst[2]}",
                    "Email": inst[4],
                    "Teléfono": inst[3] if inst[3] else "N/A",
                    "Especialidad": inst[5],
                    "Fecha Contratación": inst[6] if len(inst) > 6 else "N/A"
                } for inst in instructores]
                
                df = pd.DataFrame(datos_instructores)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Descargar CSV",
                    data=csv,
                    file_name="instructores_filtrados.csv",
                    mime="text/csv",
                    key="download_instructores"
                )
        
        with col2:
            if st.button("🔄 Limpiar Filtros", key="clear_instructores"):
                st.rerun()
        
        with col3:
            if st.button("🧹 Limpiar Selección", key="clear_selection_instructores"):
                st.session_state.instructores_seleccionados = []
                st.rerun()
    
    st.caption("ℹ️ Al eliminar un instructor, las clases relacionadas quedarán sin instructor asignado (instructor_id = NULL).")