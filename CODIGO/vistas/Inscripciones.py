import streamlit as st
from datos.inscripciones_crud import (obtener_inscripciones, insertar_inscripcion, eliminar_inscripcion, 
                                     eliminar_inscripciones_masivo, eliminar_inscripciones_por_estado, 
                                     obtener_inscripcion_por_id, actualizar_inscripcion)
from datos.estudiantes_crud import obtener_estudiantes
from datos.clases_crud import obtener_clases
from datos.generales_crud import obtener_valores_unicos

def mostrar_inscripciones():
    st.title("📝 Inscripciones - Academia 3M")
    st.markdown("---")

    # --- Formulario para agregar ---
    with st.expander("➕ Nueva Inscripción", expanded=False):
        with st.form(key="form_inscripcion"):
            
            # Obtener estudiantes para el selectbox
            estudiantes = obtener_estudiantes()
            if estudiantes:
                opciones_est = {f"{e[1]} {e[2]} - {e[7]}": e[0] for e in estudiantes}
                estudiante_seleccionado = st.selectbox("Estudiante*", [""] + list(opciones_est.keys()))
            else:
                st.warning("No hay estudiantes registrados.")
                estudiante_seleccionado = ""
                opciones_est = {}
            
            # Obtener clases para el selectbox
            clases = obtener_clases()
            if clases:
                opciones_clases = {f"{c[1]} - {c[2]} ({c[3]})": c[0] for c in clases}
                clase_seleccionada = st.selectbox("Clase*", [""] + list(opciones_clases.keys()))
            else:
                st.warning("No hay clases registradas.")
                clase_seleccionada = ""
                opciones_clases = {}
            
            # Botón de envío
            submitted = st.form_submit_button("Crear Inscripción")
            if submitted:
                if not estudiante_seleccionado or not clase_seleccionada:
                    st.error("¡Todos los campos son obligatorios!")
                else:
                    estudiante_id = opciones_est[estudiante_seleccionado]
                    clase_id = opciones_clases[clase_seleccionada]
                    
                    exito, mensaje = insertar_inscripcion(estudiante_id, clase_id)
                    if exito:
                        st.success(f"✅ {mensaje}")
                        st.rerun()
                    else:
                        st.error(f"Error al crear la inscripción: {mensaje}")

    # --- Filtros de búsqueda ---
    st.markdown("### Filtros de Búsqueda")
    
    with st.expander("🔍 Filtrar Inscripciones", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            busqueda = st.text_input("Buscar por nombre de estudiante:", key="busqueda_inscripciones")
            
        with col2:
            estados = obtener_valores_unicos("Enrollments", "status")
            estado_filtro = st.selectbox("Filtrar por estado:", ["Todos"] + estados, key="estado_filtro")

    # --- Eliminación masiva por estado ---
    if estado_filtro != "Todos":
        st.markdown("#### 🗑️ Eliminación Masiva por Estado")
        if st.button(f"🗑️ Eliminar TODAS las inscripciones '{estado_filtro}'", type="secondary"):
            st.session_state.confirmar_eliminar_estado = estado_filtro

    # --- Tabla de Inscripciones CON ELIMINACIÓN Y EDICIÓN ---
    st.markdown("### Listado de Inscripciones")
    
    inscripciones = obtener_inscripciones(
        busqueda=busqueda,
        estado=estado_filtro if estado_filtro != "Todos" else ""
    )
    
    if not inscripciones:
        if not busqueda and estado_filtro == "Todos":
            # Datos simulados con el orden de la vista: (id, fecha, estado, id_est, nombre_est, id_clase, nombre_clase)
            inscripciones = [
                (1, "2024-08-20", "Activo", 101, "Emilia Cevallos", 201, "Ballet Principiantes Lunes"),
                (2, "2024-08-21", "Activo", 102, "Daniel Salazar", 202, "Hip Hop Avanzado Martes"),
                (3, "2024-08-22", "Inactivo", 103, "Carolina Benítez", 203, "Salsa Intermedio Miércoles"),
            ]
            st.warning("⚠️ Mostrando datos simulados. Conecta tu base de datos.")
        else:
            st.info("No se encontraron inscripciones con los criterios especificados.")
            st.caption("ℹ️ Intenta cambiar los filtros de búsqueda.")
            return
    
    if busqueda or estado_filtro != "Todos":
        st.info(f"📊 Encontradas: {len(inscripciones)} inscripciones")
    
    if inscripciones:
        if "inscripciones_seleccionadas" not in st.session_state:
            st.session_state.inscripciones_seleccionadas = []
        
        st.markdown("#### Seleccionar inscripciones para acciones masivas:")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Seleccionar Todas"):
                st.session_state.inscripciones_seleccionadas = [insc[0] for insc in inscripciones]
                st.rerun()
        with col2:
            if st.button("Deseleccionar Todas"):
                st.session_state.inscripciones_seleccionadas = []
                st.rerun()
        with col3:
            if st.button("🗑️ Eliminar Seleccionadas", type="primary"):
                if st.session_state.inscripciones_seleccionadas:
                    st.session_state.mostrar_confirmacion_masiva_inscripciones = True
                else:
                    st.warning("No hay inscripciones seleccionadas")
        
        st.markdown("---")
        
        # --- TABLA CON BOTONES DE ACCIÓN ---
        for insc in inscripciones:
            col1, col2, col3, col4, col5, col6, col7 = st.columns([0.5, 0.5, 2.5, 2, 1, 1, 1])
            
            with col1:
                # Checkbox para selección múltiple
                is_selected = insc[0] in st.session_state.inscripciones_seleccionadas
                if st.checkbox("", key=f"select_insc_{insc[0]}", value=is_selected):
                    if not is_selected:
                        st.session_state.inscripciones_seleccionadas.append(insc[0])
                else:
                    if is_selected:
                        st.session_state.inscripciones_seleccionadas.remove(insc[0])
            
            with col2:
                st.write(f"**{insc[0]}**")
            
            with col3:
                # CORRECCIÓN DE ÍNDICE: insc[4] es el student_name
                st.write(f"👤 **{insc[4]}**")
            
            with col4:
                # CORRECCIÓN DE ÍNDICE: insc[6] es el class_name
                st.write(f"💃 {insc[6]}")
                # CORRECCIÓN DE ÍNDICE: insc[1] es el enrollment_date
                st.caption(f"📅 {insc[1]}")
            
            with col5:
                # CORRECCIÓN DE ÍNDICE: insc[2] es el status
                estado = insc[2]
                if estado == "Activo":
                    st.success(estado)
                elif estado == "Inactivo":
                    st.warning(estado)
                else:
                    st.info(estado)
            
            with col6:
                if st.button("✏️", key=f"edit_insc_{insc[0]}", help="Editar inscripción"):
                    st.session_state[f"editar_inscripcion_{insc[0]}"] = True
                    st.rerun()
            
            with col7:
                if st.button("🗑️", key=f"delete_insc_{insc[0]}", help="Eliminar inscripción"):
                    st.session_state[f"confirmar_eliminar_inscripcion_{insc[0]}"] = True
                    st.rerun()
        
        # --- FORMULARIOS DE EDICIÓN ---
        for insc in inscripciones:
            if st.session_state.get(f"editar_inscripcion_{insc[0]}", False):
                st.markdown("---")
                st.markdown(f"### ✏️ Editar Inscripción ID: {insc[0]}")
                
                # Obtener datos completos de la inscripción
                # Nota: obtener_inscripcion_por_id ahora usa la vista, simplificando la lógica
                inscripcion_completa = obtener_inscripcion_por_id(insc[0])
                
                if inscripcion_completa:
                    with st.form(key=f"form_editar_inscripcion_{insc[0]}"):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            estudiantes = obtener_estudiantes()
                            opciones_est = {f"{e[1]} {e[2]} - {e[7]}": e[0] for e in estudiantes}
                            estudiante_actual_id = inscripcion_completa[3] # id_estudiante
                            estudiante_actual_key = next((key for key, value in opciones_est.items() if value == estudiante_actual_id), None)
                            new_estudiante = st.selectbox("Estudiante*", list(opciones_est.keys()), index=list(opciones_est.keys()).index(estudiante_actual_key), key=f"edit_est_{insc[0]}")
                        
                        with col2:
                            clases = obtener_clases()
                            opciones_clases = {f"{c[1]} - {c[2]} ({c[3]})": c[0] for c in clases}
                            clase_actual_id = inscripcion_completa[5] # id_clase
                            clase_actual_key = next((key for key, value in opciones_clases.items() if value == clase_actual_id), None)
                            new_clase = st.selectbox("Clase*", list(opciones_clases.keys()), index=list(opciones_clases.keys()).index(clase_actual_key), key=f"edit_clase_{insc[0]}")
                        
                        with col3:
                            estados_disponibles = ["Activo", "Inactivo", "Suspendido", "Terminado"]
                            estado_actual = inscripcion_completa[2] # estado
                            new_estado = st.selectbox("Estado*", estados_disponibles, index=estados_disponibles.index(estado_actual), key=f"edit_estado_{insc[0]}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("💾 Guardar Cambios"):
                                if not new_estudiante or not new_clase or not new_estado:
                                    st.error("¡Todos los campos son obligatorios!")
                                else:
                                    new_student_id = opciones_est[new_estudiante]
                                    new_class_id = opciones_clases[new_clase]
                                    
                                    exito, mensaje = actualizar_inscripcion(
                                        insc[0], new_student_id, new_class_id, new_estado
                                    )
                                    
                                    if exito:
                                        st.success(mensaje)
                                        del st.session_state[f"editar_inscripcion_{insc[0]}"]
                                        st.rerun()
                                    else:
                                        st.error(mensaje)
                        
                        with col2:
                            if st.form_submit_button("❌ Cancelar"):
                                del st.session_state[f"editar_inscripcion_{insc[0]}"]
                                st.rerun()
        
        # --- CONFIRMACIONES DE ELIMINACIÓN INDIVIDUAL ---
        for insc in inscripciones:
            if st.session_state.get(f"confirmar_eliminar_inscripcion_{insc[0]}", False):
                st.markdown("---")
                # CORRECCIÓN DE ÍNDICES en el mensaje de confirmación
                st.warning(f"⚠️ **¿Eliminar inscripción de {insc[4]} en {insc[6]}?**")
                st.write(f"📅 **Fecha de inscripción:** {insc[1]} | 📊 **Estado:** {insc[2]}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Confirmar Eliminación", key=f"confirm_delete_insc_{insc[0]}", type="primary"):
                        exito, mensaje = eliminar_inscripcion(insc[0])
                        if exito:
                            st.success(mensaje)
                            del st.session_state[f"confirmar_eliminar_inscripcion_{insc[0]}"]
                            st.rerun()
                        else:
                            st.error(mensaje)
                
                with col2:
                    if st.button("❌ Cancelar", key=f"cancel_delete_insc_{insc[0]}"):
                        del st.session_state[f"confirmar_eliminar_inscripcion_{insc[0]}"]
                        st.rerun()
        
        # --- CONFIRMACIÓN DE ELIMINACIÓN MASIVA POR SELECCIÓN ---
        if st.session_state.get("mostrar_confirmacion_masiva_inscripciones", False):
            st.markdown("---")
            st.error(f"⚠️ **¿Eliminar {len(st.session_state.inscripciones_seleccionadas)} inscripciones seleccionadas?**")
            st.warning("Esta acción no se puede deshacer")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Confirmar Eliminación Masiva", type="primary", key="confirm_masiva_inscripciones"):
                    exito, mensaje = eliminar_inscripciones_masivo(st.session_state.inscripciones_seleccionadas)
                    if exito:
                        st.success(mensaje)
                        st.session_state.inscripciones_seleccionadas = []
                        del st.session_state["mostrar_confirmacion_masiva_inscripciones"]
                        st.rerun()
                    else:
                        st.error(mensaje)
            
            with col2:
                if st.button("❌ Cancelar Eliminación Masiva", key="cancel_masiva_inscripciones"):
                    del st.session_state["mostrar_confirmacion_masiva_inscripciones"]
                    st.rerun()
        
        # --- CONFIRMACIÓN DE ELIMINACIÓN MASIVA POR ESTADO ---
        if st.session_state.get("confirmar_eliminar_estado", False):
            estado_eliminar = st.session_state["confirmar_eliminar_estado"]
            st.markdown("---")
            st.error(f"⚠️ **¿Eliminar TODAS las inscripciones con estado '{estado_eliminar}'?**")
            st.warning("⚠️ **Esta acción eliminará permanentemente todas las inscripciones del estado y no se puede deshacer**")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Confirmar Eliminación Masiva por Estado", type="primary"):
                    exito, mensaje = eliminar_inscripciones_por_estado(estado_eliminar)
                    if exito:
                        st.success(mensaje)
                        del st.session_state["confirmar_eliminar_estado"]
                        st.rerun()
                    else:
                        st.error(mensaje)
            
            with col2:
                if st.button("❌ Cancelar Eliminación por Estado"):
                    del st.session_state["confirmar_eliminar_estado"]
                    st.rerun()
        
        # --- Estadísticas rápidas ---
        if len(inscripciones) > 0:
            st.markdown("---")
            st.markdown("### 📊 Estadísticas")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # CORRECCIÓN DE ÍNDICE: insc[2] es el status
                total_activas = len([insc for insc in inscripciones if insc[2] == "Activo"])
                st.metric("Inscripciones Activas", total_activas)
            
            with col2:
                # CORRECCIÓN DE ÍNDICE: insc[2] es el status
                total_inactivas = len([insc for insc in inscripciones if insc[2] == "Inactivo"]) 
                st.metric("Inscripciones Inactivas", total_inactivas)
            
            with col3:
                st.metric("Total Inscripciones", len(inscripciones))
        
        # --- Acciones adicionales ---
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Exportar Resultados", key="export_inscripciones"):
                import pandas as pd
                datos_inscripciones = [{
                    "ID": insc[0],
                    # CORRECCIÓN DE ÍNDICES en la exportación
                    "Estudiante": insc[4],
                    "Clase": insc[6],
                    "Fecha Inscripción": insc[1],
                    "Estado": insc[2]
                } for insc in inscripciones]
                
                df = pd.DataFrame(datos_inscripciones)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Descargar CSV",
                    data=csv,
                    file_name="inscripciones_filtradas.csv",
                    mime="text/csv",
                    key="download_inscripciones"
                )
        
        with col2:
            if st.button("🔄 Limpiar Filtros", key="clear_inscripciones"):
                st.rerun()
        
        with col3:
            if st.button("🧹 Limpiar Selección", key="clear_selection_inscripciones"):
                st.session_state.inscripciones_seleccionadas = []
                st.rerun()
    
    st.caption("ℹ️ Los cambios se aplican directamente en la base de datos PostgreSQL.")