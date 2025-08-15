import streamlit as st
import pandas as pd
from datos.reportes_crud import obtener_reporte_simple, actualizar_reporte_simple, obtener_resumen_rapido

def mostrar_reportes():
    st.title("📊 Reporte Simple - Academia 3M")
    st.markdown("---")

    # Botón para actualizar el reporte
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if st.button("🔄 Actualizar Reporte", type="primary"):
            exito, mensaje = actualizar_reporte_simple()
            if exito:
                st.success(mensaje)
                st.rerun()
            else:
                st.error(f"Error: {mensaje}")
    
    with col2:
        st.info("💡 Haz clic en 'Actualizar Reporte' para obtener los datos más recientes")

    st.markdown("---")

    # === RESUMEN RÁPIDO ===
    st.markdown("### 📈 Resumen Rápido")
    
    resumen = obtener_resumen_rapido()
    
    if resumen:
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        with col1:
            st.metric("Total Clases", resumen[0] or 0)
        with col2:
            st.metric("Total Estudiantes", resumen[1] or 0)
        with col3:
            st.metric("Ingresos Totales", f"${resumen[2] or 0:.2f}")
        with col4:
            st.metric("Ocupación Promedio", f"{resumen[3] or 0:.1f}%")
        with col5:
            st.metric("Clases Llenas", resumen[4] or 0)
        with col6:
            st.metric("Clases Vacías", resumen[5] or 0)

    st.markdown("---")

    # === TABLA PRINCIPAL ===
    st.markdown("### 📋 Detalle por Clase")
    
    datos_reporte = obtener_reporte_simple()
    
    if datos_reporte:
        # Convertir a DataFrame
        df = pd.DataFrame(datos_reporte, columns=[
            'Clase', 'Instructor', 'Día', 'Inscritos', 
            'Capacidad', 'Ocupación %', 'Ingresos $', 'Estado', 'Actualización'
        ])
        
        # Mostrar tabla con colores
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Clase": st.column_config.TextColumn("Clase", width="medium"),
                "Instructor": st.column_config.TextColumn("Instructor", width="medium"),
                "Día": st.column_config.TextColumn("Día", width="small"),
                "Inscritos": st.column_config.NumberColumn("Inscritos", width="small"),
                "Capacidad": st.column_config.NumberColumn("Capacidad", width="small"),
                "Ocupación %": st.column_config.NumberColumn("Ocupación %", format="%.1f%%", width="small"),
                "Ingresos $": st.column_config.NumberColumn("Ingresos $", format="$%.2f", width="medium"),
                "Estado": st.column_config.TextColumn("Estado", width="small"),
                "Actualización": st.column_config.DatetimeColumn("Última Actualización", width="medium")
            }
        )
        
        # === ESTADÍSTICAS ADICIONALES ===
        st.markdown("---")
        st.markdown("### 📊 Estadísticas por Estado")
        
        # Contar por estado
        estados = df['Estado'].value_counts()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            llenas = estados.get('LLENA', 0)
            st.metric("🔴 Clases Llenas", llenas)
            if llenas > 0:
                clases_llenas = df[df['Estado'] == 'LLENA']['Clase'].tolist()
                st.write("📝 " + ", ".join(clases_llenas[:3]))
        
        with col2:
            disponibles = estados.get('DISPONIBLE', 0) 
            st.metric("🟡 Clases Disponibles", disponibles)
            if disponibles > 0:
                st.write("✅ Tienen cupos libres")
        
        with col3:
            vacias = estados.get('VACIA', 0)
            st.metric("⚪ Clases Vacías", vacias)
            if vacias > 0:
                clases_vacias = df[df['Estado'] == 'VACIA']['Clase'].tolist()
                st.write("⚠️ " + ", ".join(clases_vacias[:2]))

        # === TOP 5 CLASES ===
        st.markdown("---")
        st.markdown("### 🏆 Top 5 Clases Más Populares")
        
        top_clases = df.nlargest(5, 'Inscritos')[['Clase', 'Inscritos', 'Ocupación %', 'Estado']]
        st.dataframe(top_clases, use_container_width=True, hide_index=True)

        # === EXPORTACIÓN ===
        st.markdown("---")
        st.markdown("### 📥 Exportar Datos")
        
        csv = df.to_csv(index=False)
        st.download_button(
            label="📄 Descargar Reporte CSV",
            data=csv,
            file_name=f"reporte_academia_3m.csv",
            mime="text/csv"
        )

    else:
        st.warning("⚠️ No hay datos en el reporte. Haz clic en 'Actualizar Reporte' para generar los datos.")
        
        # Mostrar datos de ejemplo
        st.markdown("#### 📋 Estructura del Reporte (Ejemplo)")
        ejemplo_data = {
            'Clase': ['Ballet Principiantes', 'Hip Hop Avanzado', 'Salsa Intermedio'],
            'Instructor': ['Sofía Rodríguez', 'Javier Pérez', 'Mariana Gómez'],
            'Día': ['Lunes', 'Martes', 'Miércoles'],
            'Inscritos': [12, 8, 15],
            'Capacidad': [15, 12, 18],
            'Ocupación %': [80.0, 66.7, 83.3],
            'Ingresos $': [600.00, 520.00, 825.00],
            'Estado': ['DISPONIBLE', 'DISPONIBLE', 'DISPONIBLE']
        }
        df_ejemplo = pd.DataFrame(ejemplo_data)
        st.dataframe(df_ejemplo, use_container_width=True, hide_index=True)

    st.caption("ℹ️ Este reporte se genera directamente desde la tabla 'ReporteSimple' en PostgreSQL")

    # === INSTRUCCIONES ===
    with st.expander("📖 Instrucciones de Uso"):
        st.markdown("""
        **🔄 Actualizar Reporte:** Regenera los datos desde las tablas principales
        
        **📊 Estados de las clases:**
        - 🔴 **LLENA:** Clase con cupo completo
        - 🟡 **DISPONIBLE:** Clase con estudiantes pero con cupos libres  
        - ⚪ **VACIA:** Clase sin estudiantes inscritos
        
        **💡 Consejos:**
        - Actualiza el reporte regularmente para datos precisos
        - Las clases vacías pueden necesitar promoción
        - Las clases llenas pueden requerir apertura de horarios adicionales
        """)