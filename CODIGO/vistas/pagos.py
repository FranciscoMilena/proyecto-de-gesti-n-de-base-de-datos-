import streamlit as st
from datos.pagos_crud import (obtener_pagos, insertar_pago, eliminar_pago, eliminar_pagos_por_mes, 
                             obtener_pago_por_id, actualizar_pago)
from datos.estudiantes_crud import obtener_estudiantes
from datos.generales_crud import obtener_valores_unicos

def mostrar_pagos():
    st.title("💰 Pagos - Academia 3M")
    st.markdown("---")

    # --- Formulario para agregar ---
    with st.expander("➕ Registrar Nuevo Pago", expanded=False):
        with st.form(key="form_pago"):
            
            estudiantes = obtener_estudiantes()
            if estudiantes:
                opciones_est = {f"{e[1]} {e[2]} - {e[7]}": e[0] for e in estudiantes}
                estudiante_seleccionado = st.selectbox("Estudiante*", [""] + list(opciones_est.keys()))
            else:
                st.warning("No hay estudiantes registrados.")
                estudiante_seleccionado = ""
                opciones_est = {}
            
            col1, col2 = st.columns(2)
            with col1:
                amount = st.number_input("Monto ($)*", min_value=0.0, value=50.0, format="%.2f")
                payment_method = st.selectbox("Método de Pago*", [
                    "", "Efectivo", "Tarjeta de Crédito", "Transferencia Bancaria", "PayPal"
                ])
            
            with col2:
                meses = [
                    "Enero 2024", "Febrero 2024", "Marzo 2024", "Abril 2024",
                    "Mayo 2024", "Junio 2024", "Julio 2024", "Agosto 2024",
                    "Septiembre 2024", "Octubre 2024", "Noviembre 2024", "Diciembre 2024"
                ]
                payment_month = st.selectbox("Mes de Pago*", [""] + meses)
            
            submitted = st.form_submit_button("Registrar Pago")
            if submitted:
                if not estudiante_seleccionado or not payment_method or not payment_month:
                    st.error("¡Todos los campos son obligatorios!")
                elif amount <= 0:
                    st.error("El monto debe ser mayor a 0!")
                else:
                    student_id = opciones_est[estudiante_seleccionado]
                    
                    if insertar_pago(student_id, amount, payment_method, payment_month):
                        st.success("✅ Pago registrado exitosamente.")
                        st.rerun()
                    else:
                        st.error("Error al registrar el pago.")

    # --- Filtros de búsqueda ---
    st.markdown("### Filtros de Búsqueda")
    
    with st.expander("🔍 Filtrar Pagos", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            busqueda = st.text_input("Buscar por nombre de estudiante:", key="busqueda_pagos")
            metodos = obtener_valores_unicos("Payments", "payment_method")
            metodo_filtro = st.selectbox("Filtrar por método:", ["Todos"] + metodos, key="metodo_filtro")
            
        with col2:
            meses = obtener_valores_unicos("Payments", "payment_month")
            mes_filtro = st.selectbox("Filtrar por mes:", ["Todos"] + meses, key="mes_filtro")

    # --- Eliminación masiva por mes ---
    if mes_filtro != "Todos":
        st.markdown("#### 🗑️ Eliminación Masiva por Mes")
        if st.button(f"🗑️ Eliminar TODOS los pagos de {mes_filtro}", type="secondary"):
            st.session_state.confirmar_eliminar_mes = mes_filtro

    # --- Tabla de Pagos CON ELIMINACIÓN ---
    st.markdown("### Listado de Pagos")
    
    pagos = obtener_pagos(
        busqueda=busqueda,
        metodo=metodo_filtro if metodo_filtro != "Todos" else "",
        mes=mes_filtro if mes_filtro != "Todos" else ""
    )
    
    if not pagos:
        if not busqueda and metodo_filtro == "Todos" and mes_filtro == "Todos":
            pagos = [
                (1, "Emilia Cevallos", 50.00, "2024-09-01", "Tarjeta de Crédito", "Septiembre 2024", "Pagado"),
                (2, "Daniel Salazar", 65.00, "2024-09-01", "Transferencia Bancaria", "Septiembre 2024", "Pagado"),
                (3, "Carolina Benítez", 55.00, "2024-09-02", "Efectivo", "Septiembre 2024", "Pagado"),
            ]
            st.warning("⚠️ Mostrando datos simulados. Conecta tu base de datos.")
        else:
            st.info("No se encontraron pagos con los criterios especificados.")
            return
    
    if busqueda or metodo_filtro != "Todos" or mes_filtro != "Todos":
        st.info(f"📊 Encontrados: {len(pagos)} pagos")
    
    # --- TABLA CON BOTONES DE ELIMINACIÓN ---
    if pagos:
        # Encabezados de la tabla
        col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([0.5, 2, 1, 1.5, 1, 1, 1, 1])
        col1.markdown("**ID**")
        col2.markdown("**Estudiante**")
        col3.markdown("**Monto**")
        col4.markdown("**Método**")
        col5.markdown("**Mes**")
        col6.markdown("**Estado**")
        col7.markdown("**Editar**")
        col8.markdown("**Eliminar**")
        st.markdown("---")
        
        # Filas con botones de eliminación y edición
        for pago in pagos:
            col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([0.5, 2, 1, 1.5, 1, 1, 1, 1])
            
            col1.write(pago[0])
            col2.write(pago[1])
            col3.write(f"${pago[2]:.2f}")
            col4.write(pago[4])
            col5.write(pago[5])
            
            # Estado con color
            estado = pago[6]
            if estado == "Pagado":
                col6.success(estado)
            else:
                col6.warning(estado)
            
            # Botón de edición
            with col7:
                if st.button("✏️", key=f"edit_pago_{pago[0]}", help="Editar pago"):
                    st.session_state[f"editar_pago_{pago[0]}"] = True
                    st.rerun()
            
            # Botón de eliminación
            with col8:
                if st.button("🗑️", key=f"delete_pago_{pago[0]}", help="Eliminar pago"):
                    st.session_state[f"confirmar_eliminar_pago_{pago[0]}"] = True
                    st.rerun()
        
        # --- FORMULARIOS DE EDICIÓN ---
        for pago in pagos:
            if st.session_state.get(f"editar_pago_{pago[0]}", False):
                st.markdown("---")
                st.markdown(f"### ✏️ Editar Pago ID: {pago[0]}")
                
                # Obtener datos completos del pago
                pago_completo = obtener_pago_por_id(pago[0])
                
                if pago_completo:
                    with st.form(key=f"form_editar_pago_{pago[0]}"):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            # Estudiantes
                            estudiantes = obtener_estudiantes()
                            opciones_est = {f"{e[1]} {e[2]} - {e[7]}": e[0] for e in estudiantes}
                            estudiante_actual_idx = 0
                            for i, (key, value) in enumerate(opciones_est.items()):
                                if value == pago_completo[1]:  # student_id
                                    estudiante_actual_idx = i
                                    break
                            
                            new_estudiante = st.selectbox("Estudiante*", list(opciones_est.keys()), index=estudiante_actual_idx, key=f"edit_pest_{pago[0]}")
                            
                            # Monto
                            new_amount = st.number_input("Monto ($)*", min_value=0.0, value=float(pago_completo[2]) if pago_completo[2] else 0.0, format="%.2f", key=f"edit_pamount_{pago[0]}")
                        
                        with col2:
                            # Método de pago
                            metodos_disponibles = ["Efectivo", "Tarjeta de Crédito", "Transferencia Bancaria", "PayPal"]
                            metodo_actual_idx = 0
                            if pago_completo[4] in metodos_disponibles:
                                metodo_actual_idx = metodos_disponibles.index(pago_completo[4])
                            
                            new_payment_method = st.selectbox("Método de Pago*", metodos_disponibles, index=metodo_actual_idx, key=f"edit_pmethod_{pago[0]}")
                            
                            # Mes de pago
                            meses_disponibles = [
                                "Enero 2024", "Febrero 2024", "Marzo 2024", "Abril 2024",
                                "Mayo 2024", "Junio 2024", "Julio 2024", "Agosto 2024",
                                "Septiembre 2024", "Octubre 2024", "Noviembre 2024", "Diciembre 2024"
                            ]
                            mes_actual_idx = 0
                            if pago_completo[5] in meses_disponibles:
                                mes_actual_idx = meses_disponibles.index(pago_completo[5])
                            
                            new_payment_month = st.selectbox("Mes de Pago*", meses_disponibles, index=mes_actual_idx, key=f"edit_pmonth_{pago[0]}")
                        
                        with col3:
                            # Estado del pago
                            estados_disponibles = ["Pagado", "Pendiente", "Rechazado", "Reembolsado"]
                            estado_actual_idx = 0
                            if pago_completo[6] in estados_disponibles:
                                estado_actual_idx = estados_disponibles.index(pago_completo[6])
                            
                            new_status = st.selectbox("Estado*", estados_disponibles, index=estado_actual_idx, key=f"edit_pstatus_{pago[0]}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.form_submit_button("💾 Guardar Cambios"):
                                if not new_estudiante or not new_payment_method or not new_payment_month:
                                    st.error("¡Los campos con * son obligatorios!")
                                elif new_amount <= 0:
                                    st.error("El monto debe ser mayor a 0!")
                                else:
                                    new_student_id = opciones_est[new_estudiante]
                                    
                                    exito, mensaje = actualizar_pago(
                                        pago[0], new_student_id, new_amount, new_payment_method, new_payment_month, new_status
                                    )
                                    
                                    if exito:
                                        st.success(mensaje)
                                        del st.session_state[f"editar_pago_{pago[0]}"]
                                        st.rerun()
                                    else:
                                        st.error(mensaje)
                        
                        with col2:
                            if st.form_submit_button("❌ Cancelar"):
                                del st.session_state[f"editar_pago_{pago[0]}"]
                                st.rerun()
        
        # --- CONFIRMACIONES DE ELIMINACIÓN INDIVIDUAL ---
        for pago in pagos:
            if st.session_state.get(f"confirmar_eliminar_pago_{pago[0]}", False):
                st.markdown("---")
                st.warning(f"⚠️ **¿Eliminar pago de ${pago[2]:.2f} de {pago[1]}?**")
                st.write(f"📅 **Fecha:** {pago[3]} | 💳 **Método:** {pago[4]} | 📆 **Mes:** {pago[5]}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Confirmar Eliminación", key=f"confirm_delete_pago_{pago[0]}", type="primary"):
                        exito, mensaje = eliminar_pago(pago[0])
                        if exito:
                            st.success(mensaje)
                            del st.session_state[f"confirmar_eliminar_pago_{pago[0]}"]
                            st.rerun()
                        else:
                            st.error(mensaje)
                
                with col2:
                    if st.button("❌ Cancelar", key=f"cancel_delete_pago_{pago[0]}"):
                        del st.session_state[f"confirmar_eliminar_pago_{pago[0]}"]
                        st.rerun()
        
        # --- CONFIRMACIÓN DE ELIMINACIÓN MASIVA POR MES ---
        if st.session_state.get("confirmar_eliminar_mes", False):
            mes_eliminar = st.session_state["confirmar_eliminar_mes"]
            st.markdown("---")
            st.error(f"⚠️ **¿Eliminar TODOS los pagos de {mes_eliminar}?**")
            st.warning("⚠️ **Esta acción eliminará permanentemente todos los pagos del mes y no se puede deshacer**")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Confirmar Eliminación Masiva", type="primary"):
                    exito, mensaje = eliminar_pagos_por_mes(mes_eliminar)
                    if exito:
                        st.success(mensaje)
                        del st.session_state["confirmar_eliminar_mes"]
                        st.rerun()
                    else:
                        st.error(mensaje)
            
            with col2:
                if st.button("❌ Cancelar Eliminación Masiva"):
                    del st.session_state["confirmar_eliminar_mes"]
                    st.rerun()
        
        # --- Estadísticas financieras ---
        if len(pagos) > 0:
            st.markdown("---")
            st.markdown("### 💰 Estadísticas Financieras")
            
            total_pagos = sum([float(pago[2]) for pago in pagos])
            promedio_pago = total_pagos / len(pagos) if len(pagos) > 0 else 0
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total de Ingresos", f"${total_pagos:.2f}")
            
            with col2:
                st.metric("Número de Pagos", len(pagos))
            
            with col3:
                st.metric("Promedio por Pago", f"${promedio_pago:.2f}")
            
            with col4:
                metodos_count = {}
                for pago in pagos:
                    metodo = pago[4]
                    metodos_count[metodo] = metodos_count.get(metodo, 0) + 1
                
                if metodos_count:
                    metodo_popular = max(metodos_count, key=metodos_count.get)
                    st.metric("Método Más Usado", metodo_popular)
        
        # --- Acciones adicionales ---
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Exportar Resultados", key="export_pagos"):
                import pandas as pd
                datos_pagos = [{
                    "ID": pago[0],
                    "Estudiante": pago[1],
                    "Monto": f"${pago[2]:.2f}",
                    "Fecha Pago": pago[3],
                    "Método": pago[4],
                    "Mes": pago[5],
                    "Estado": pago[6]
                } for pago in pagos]
                
                df = pd.DataFrame(datos_pagos)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Descargar CSV",
                    data=csv,
                    file_name="pagos_filtrados.csv",
                    mime="text/csv",
                    key="download_pagos"
                )
        
        with col2:
            if st.button("🔄 Limpiar Filtros", key="clear_pagos"):
                st.rerun()
    
    st.caption("ℹ️ Las eliminaciones se aplican directamente en la base de datos PostgreSQL y no se pueden deshacer.")