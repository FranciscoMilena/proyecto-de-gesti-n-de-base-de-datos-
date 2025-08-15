import streamlit as st
from datetime import datetime
from datos.estudiantes_crud import (obtener_estudiantes, insertar_estudiante, eliminar_estudiante, 
                                   obtener_dependencias_estudiante, eliminar_estudiantes_masivo,
                                   obtener_estudiante_por_id, actualizar_estudiante)
from datos.generales_crud import obtener_valores_unicos

def mostrar_estudiantes():
    st.title("👩‍🎓 Estudiantes de Academia 3M")
    st.markdown("---")

    # --- Formulario para agregar ---
    with st.expander("➕ Agregar Nuevo Estudiante", expanded=False):
        with st.form(key="form_estudiante"):
            
            # Campos del formulario
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("Primer Nombre*", placeholder="Ej: María")
                date_of_birth = st.date_input("Fecha de Nacimiento")
                phone_number = st.text_input("Teléfono", placeholder="Ej: 0991234567")
                address = st.text_area("Dirección", placeholder="Ej: Av. Siempre Viva 123, Quito")
            
            with col2:
                last_name = st.text_input("Apellido*", placeholder="Ej: García")
                gender = st.selectbox("Género", ["", "Masculino", "Femenino", "Otro"])
                email = st.text_input("Email*", placeholder="Ej: maria@email.com")
                medical_conditions = st.text_area("Condiciones Médicas", placeholder="Ej: Asma leve (opcional)")
            
            # Botón de envío
            submitted = st.form_submit_button("Guardar Estudiante")
            if submitted:
                if not first_name or not last_name or not email:
                    st.error("¡Los campos con * son obligatorios!")
                else:
                    if insertar_estudiante(first_name, last_name, date_of_birth, gender, address, phone_number, email, medical_conditions):
                        st.success(f"✅ Estudiante '{first_name} {last_name}' agregado exitosamente.")
                        st.rerun()
                    else:
                        st.error("Error al guardar el estudiante.")

    # --- Filtros de búsqueda ---
    st.markdown("### Filtros de Búsqueda")
    
    with st.expander("🔍 Filtrar Estudiantes", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            busqueda = st.text_input("Buscar por nombre o email:", key="busqueda_estudiantes")
            
        with col2:
            generos = obtener_valores_unicos("Students", "gender")
            genero_filtro = st.selectbox("Filtrar por género:", ["Todos"] + generos, key="genero_filtro")
    
    # --- Tabla de Estudiantes CON ELIMINACIÓN Y EDICIÓN ---
    st.markdown("### Listado de Estudiantes")
    
    estudiantes = obtener_estudiantes(
        busqueda=busqueda,
        genero=genero_filtro if genero_filtro != "Todos" else ""
    )
    
    if not estudiantes:
        if not busqueda and genero_filtro == "Todos":
            estudiantes = [
                (1, "Emilia", "Cevallos", "2005-03-10", "Femenino", "Av. Siempre Viva 123, Quito", "0991112233", "emilia.c@email.com", "2024-01-01", None),
                (2, "Daniel", "Salazar", "2004-07-22", "Masculino", "Calle El Sol 456, Guayaquil", "0982223344", "daniel.s@email.com", "2024-01-05", "Asma leve"),
                (3, "Carolina", "Benítez", "2006-01-15", "Femenino", "Conjunto Las Flores 789, Cuenca", "0973334455", "carolina.b@email.com", "2024-02-01", None),
            ]
            st.warning("⚠️ Mostrando datos simulados. Conecta tu base de datos.")
        else:
            st.info("No se encontraron estudiantes con los criterios especificados.")
            return
    
    if busqueda or genero_filtro != "Todos":
        st.info(f"📊 Encontrados: {len(estudiantes)} estudiantes")
    
    # --- SELECCIÓN MÚLTIPLE PARA ELIMINACIÓN MASIVA ---
    if estudiantes:
        if "estudiantes_seleccionados" not in st.session_state:
            st.session_state.estudiantes_seleccionados = []
        
        st.markdown("#### Seleccionar estudiantes para acciones masivas:")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Seleccionar Todos"):
                st.session_state.estudiantes_seleccionados = [est[0] for est in estudiantes]
                st.rerun()
        with col2:
            if st.button("Deseleccionar Todos"):
                st.session_state.estudiantes_seleccionados = []
                st.rerun()
        with col3:
            if st.button("🗑️ Eliminar Seleccionados", type="primary"):
                if st.session_state.estudiantes_seleccionados:
                    st.session_state.mostrar_confirmacion_masiva = True
                else:
                    st.warning("No hay estudiantes seleccionados")
        
        st.markdown("---")
        
        # --- TABLA CON BOTONES DE ACCIÓN ---
        for est in estudiantes:
            col1, col2, col3, col4, col5, col6 = st.columns([0.5, 1, 2, 2, 1, 1])
            
            with col1:
                # Checkbox para selección múltiple
                if st.checkbox("", key=f"select_{est[0]}", value=est[0] in st.session_state.estudiantes_seleccionados):
                    if est[0] not in st.session_state.estudiantes_seleccionados:
                        st.session_state.estudiantes_seleccionados.append(est[0])
                else:
                    if est[0] in st.session_state.estudiantes_seleccionados:
                        st.session_state.estudiantes_seleccionados.remove(est[0])
            
            with col2:
                st.write(f"**ID:** {est[0]}")
            
            with col3:
                st.write(f"**{est[1]} {est[2]}**")
                st.caption(f"📧 {est[7]}")
            
            with col4:
                st.write(f"📱 {est[6] if est[6] else 'N/A'}")
                st.caption(f"👤 {est[4] if est[4] else 'N/A'}")
            
            with col5:
                if st.button("✏️", key=f"edit_{est[0]}", help="Editar estudiante"):
                    st.session_state[f"editar_estudiante_{est[0]}"] = True
                    st.rerun()
            
            with col6:
                if st.button("🗑️", key=f"delete_{est[0]}", help="Eliminar estudiante"):
                    st.session_state[f"confirmar_eliminar_{est[0]}"] = True
                    st.rerun()
        
        # --- FORMULARIOS DE EDICIÓN ---
        for est in estudiantes:
            if st.session_state.get(f"editar_estudiante_{est[0]}", False):
                st.markdown("---")
                st.markdown(f"### ✏️ Editar Estudiante: {est[1]} {est[2]}")
                
                # Obtener datos completos del estudiante
                estudiante_completo = obtener_estudiante_por_id(est[0])
                
                if estudiante_completo:
                    with st.form(key=f"form_editar_estudiante_{est[0]}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            new_first_name = st.text_input("Primer Nombre*", value=estudiante_completo[1], key=f"edit_fname_{est[0]}")
                            
                            # Manejar fecha de nacimiento
                            fecha_nac = estudiante_completo[3] if estudiante_completo[3] else datetime.now().date()
                            if isinstance(fecha_nac, str):
                                try:
                                    fecha_nac = datetime.strptime(fecha_nac, "%Y-%m-%d").date()
                                except:
                                    fecha_nac = datetime.now().date()
                            
                            new_date_of_birth = st.date_input("Fecha de Nacimiento", value=fecha_nac, key=f"edit_birth_{est[0]}")
                            new_phone_number = st.text_input("Teléfono", value=estudiante_completo[6] if estudiante_completo[6] else "", key=f"edit_phone_{est[0]}")
                            new_address = st.text_area("Dirección", value=estudiante_completo[5] if estudiante_completo[5] else "", key=f"edit_address_{est[0]}")
                        
                        with col2:
                            new_last_name = st.text_input("Apellido*", value=estudiante_completo[2], key=f"edit_lname_{est[0]}")
                            
                            # Género con índice correcto
                            generos_disponibles = ["", "Masculino", "Femenino", "Otro"]
                            genero_actual_idx = 0
                            if estudiante_completo[4] in generos_disponibles:
                                genero_actual_idx = generos_disponibles.index(estudiante_completo[4])
                            
                            new_gender = st.selectbox("Género", generos_disponibles, index=genero_actual_idx, key=f"edit_gender_{est[0]}")
                            new_email = st.text_input("Email*", value=estudiante_completo[7], key=f"edit_email_{est[0]}")
                            new_medical_conditions = st.text_area("Condiciones Médicas", value=estudiante_completo[9] if estudiante_completo[9] else "", key=f"edit_medical_{est[0]}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("💾 Guardar Cambios"):
                                if not new_first_name or not new_last_name or not new_email:
                                    st.error("¡Los campos con * son obligatorios!")
                                else:
                                    exito, mensaje = actualizar_estudiante(
                                        est[0], new_first_name, new_last_name, new_date_of_birth, 
                                        new_gender, new_address, new_phone_number, new_email, new_medical_conditions
                                    )
                                    
                                    if exito:
                                        st.success(mensaje)
                                        del st.session_state[f"editar_estudiante_{est[0]}"]
                                        st.rerun()
                                    else:
                                        st.error(mensaje)
                        
                        with col2:
                            if st.form_submit_button("❌ Cancelar"):
                                del st.session_state[f"editar_estudiante_{est[0]}"]
                                st.rerun()
        
        # --- CONFIRMACIÓN DE ELIMINACIÓN INDIVIDUAL ---
        for est in estudiantes:
            if st.session_state.get(f"confirmar_eliminar_{est[0]}", False):
                st.markdown("---")
                st.warning(f"⚠️ **¿Eliminar estudiante {est[1]} {est[2]}?**")
                
                # Mostrar dependencias
                dependencias = obtener_dependencias_estudiante(est[0])
                if any(dependencias.values()):
                    st.info("📋 **Registros relacionados que se verán afectados:**")
                    if dependencias.get('inscripciones', 0) > 0:
                        st.write(f"• {dependencias['inscripciones']} inscripciones (se mantendrán sin estudiante)")
                    if dependencias.get('pagos', 0) > 0:
                        st.write(f"• {dependencias['pagos']} pagos (se mantendrán sin estudiante)")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Confirmar Eliminación", key=f"confirm_delete_{est[0]}", type="primary"):
                        exito, mensaje = eliminar_estudiante(est[0])
                        if exito:
                            st.success(mensaje)
                            del st.session_state[f"confirmar_eliminar_{est[0]}"]
                            st.rerun()
                        else:
                            st.error(mensaje)
                
                with col2:
                    if st.button("❌ Cancelar", key=f"cancel_delete_{est[0]}"):
                        del st.session_state[f"confirmar_eliminar_{est[0]}"]
                        st.rerun()
        
        # --- CONFIRMACIÓN DE ELIMINACIÓN MASIVA ---
        if st.session_state.get("mostrar_confirmacion_masiva", False):
            st.markdown("---")
            st.error(f"⚠️ **¿Eliminar {len(st.session_state.estudiantes_seleccionados)} estudiantes seleccionados?**")
            st.warning("Esta acción no se puede deshacer")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Confirmar Eliminación Masiva", type="primary", key="confirm_masiva"):
                    exito, mensaje = eliminar_estudiantes_masivo(st.session_state.estudiantes_seleccionados)
                    if exito:
                        st.success(mensaje)
                        st.session_state.estudiantes_seleccionados = []
                        del st.session_state["mostrar_confirmacion_masiva"]
                        st.rerun()
                    else:
                        st.error(mensaje)
            
            with col2:
                if st.button("❌ Cancelar Eliminación Masiva", key="cancel_masiva"):
                    del st.session_state["mostrar_confirmacion_masiva"]
                    st.rerun()
        
        # --- Acciones adicionales ---
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Exportar Resultados", key="export_estudiantes"):
                import pandas as pd
                datos_estudiantes = [{
                    "ID": est[0],
                    "Nombre": f"{est[1]} {est[2]}",
                    "Email": est[7],
                    "Teléfono": est[6] if est[6] else "N/A",
                    "Género": est[4] if est[4] else "N/A"
                } for est in estudiantes]
                
                df = pd.DataFrame(datos_estudiantes)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Descargar CSV",
                    data=csv,
                    file_name="estudiantes_filtrados.csv",
                    mime="text/csv",
                    key="download_estudiantes"
                )
        
        with col2:
            if st.button("🔄 Limpiar Filtros", key="clear_estudiantes"):
                st.rerun()
        
        with col3:
            if st.button("🧹 Limpiar Selección", key="clear_selection_estudiantes"):
                st.session_state.estudiantes_seleccionados = []
                st.rerun()
    
    st.caption("ℹ️ Los cambios se aplican directamente en la base de datos PostgreSQL.")