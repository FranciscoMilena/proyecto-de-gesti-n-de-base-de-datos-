import streamlit as st
import pandas as pd
from math import ceil
from datos.estudiantes_crud import obtener_estudiantes
from datos.clases_crud import obtener_clases
from datos.inscripciones_crud import obtener_inscripciones
from datos.pagos_crud import obtener_pagos
from datos.generales_crud import obtener_totales_por_tipo, obtener_valores_unicos
from config import get_connection

def mostrar_buscador_con_paginacion():
    st.title("📊 Reportes con Paginación - Academia 3M")
    st.markdown("---")

    # --- Selección de tipo de reporte ---
    tipo_reporte = st.selectbox(
        "Seleccionar tipo de reporte:",
        ["Estudiantes", "Clases", "Inscripciones", "Pagos"]
    )

    # --- Configurar filtros dinámicos según el tipo ---
    filtros = {}
    
    with st.expander("🔍 Filtros", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            if tipo_reporte == "Estudiantes":
                filtros["busqueda"] = st.text_input("Buscar por nombre o email:")
                # Obtener géneros únicos de la BD
                generos = obtener_valores_unicos("Students", "gender")
                filtros["genero"] = st.selectbox("Género:", ["Todos"] + generos)
                
            elif tipo_reporte == "Clases":
                filtros["busqueda"] = st.text_input("Buscar por nombre de clase:")
                # Obtener estilos únicos de la BD
                estilos = obtener_valores_unicos("DanceStyles", "style_name")
                filtros["estilo"] = st.selectbox("Estilo de Danza:", ["Todos"] + estilos)
                
            elif tipo_reporte == "Inscripciones":
                filtros["busqueda"] = st.text_input("Buscar por nombre de estudiante:")
                # Obtener estados únicos de la BD
                estados = obtener_valores_unicos("Enrollments", "status")
                filtros["estado"] = st.selectbox("Estado:", ["Todos"] + estados)
                
            else:  # Pagos
                filtros["busqueda"] = st.text_input("Buscar por nombre de estudiante:")
                # Obtener métodos únicos de la BD
                metodos = obtener_valores_unicos("Payments", "payment_method")
                filtros["metodo"] = st.selectbox("Método de Pago:", ["Todos"] + metodos)
        
        with col2:
            if tipo_reporte == "Clases":
                # Obtener instructores únicos de la BD
                try:
                    conn = get_connection()
                    if conn:
                        with conn.cursor() as cursor:
                            cursor.execute("SELECT DISTINCT CONCAT(first_name, ' ', last_name) FROM Instructors ORDER BY 1")
                            instructores = [row[0] for row in cursor.fetchall()]
                        conn.close()
                    else:
                        instructores = []
                except:
                    instructores = []
                filtros["instructor"] = st.selectbox("Instructor:", ["Todos"] + instructores)
                
            elif tipo_reporte == "Pagos":
                # Obtener meses únicos de la BD
                meses = obtener_valores_unicos("Payments", "payment_month")
                filtros["mes"] = st.selectbox("Mes:", ["Todos"] + meses)

    # --- Configurar Paginación ---
    items_por_pagina = 10
    
    # Obtener total de registros con filtros aplicados en BD
    total_registros = obtener_totales_por_tipo(tipo_reporte, filtros)
    total_paginas = ceil(total_registros / items_por_pagina) if total_registros > 0 else 1
    
    if total_paginas > 0:
        pagina = st.number_input("Página:", min_value=1, max_value=total_paginas, value=1)
    else:
        pagina = 1
    
    # Calcular offset para la consulta
    offset = (pagina - 1) * items_por_pagina
    
    # --- Obtener datos paginados DIRECTAMENTE DE LA BD ---
    if tipo_reporte == "Estudiantes":
        datos = obtener_estudiantes(
            busqueda=filtros.get("busqueda", ""),
            genero=filtros.get("genero", "") if filtros.get("genero") != "Todos" else "",
            limite=items_por_pagina,
            offset=offset
        )
        # Convertir a formato dict
        datos_dict = [
            {"id": est[0], "nombre": f"{est[1]} {est[2]}", "email": est[7], 
             "telefono": est[6] if est[6] else "", "genero": est[4] if est[4] else "N/A"}
            for est in datos
        ]
        
    elif tipo_reporte == "Clases":
        datos = obtener_clases(
            busqueda=filtros.get("busqueda", ""),
            estilo=filtros.get("estilo", "") if filtros.get("estilo") != "Todos" else "",
            instructor=filtros.get("instructor", "") if filtros.get("instructor") != "Todos" else "",
            limite=items_por_pagina,
            offset=offset
        )
        # Convertir a formato dict
        datos_dict = [
            {"id": clase[0], "nombre": clase[1], "estilo": clase[2], 
             "instructor": clase[7] if len(clase) > 7 else "N/A", 
             "precio": float(clase[8]) if len(clase) > 8 and clase[8] else 0}
            for clase in datos
        ]
        
    elif tipo_reporte == "Inscripciones":
        datos = obtener_inscripciones(
            busqueda=filtros.get("busqueda", ""),
            estado=filtros.get("estado", "") if filtros.get("estado") != "Todos" else "",
            limite=items_por_pagina,
            offset=offset
        )
        # Convertir a formato dict
        datos_dict = [
            {"id": insc[0], "estudiante": insc[1], "clase": insc[2], 
             "fecha": str(insc[3]) if insc[3] else "N/A", "estado": insc[4]}
            for insc in datos
        ]
        
    else:  # Pagos
        datos = obtener_pagos(
            busqueda=filtros.get("busqueda", ""),
            metodo=filtros.get("metodo", "") if filtros.get("metodo") != "Todos" else "",
            mes=filtros.get("mes", "") if filtros.get("mes") != "Todos" else "",
            limite=items_por_pagina,
            offset=offset
        )
        # Convertir a formato dict
        datos_dict = [
            {"id": pago[0], "estudiante": pago[1], "monto": float(pago[2]) if pago[2] else 0, 
             "metodo": pago[4], "mes": pago[5], "estado": pago[6]}
            for pago in datos
        ]

    # Info de paginación
    registros_mostrados = len(datos_dict)
    st.caption(f"Mostrando {registros_mostrados} de {total_registros} resultados. Página {pagina} de {total_paginas}")
    
    # --- Tabla de Resultados ---
    if datos_dict:
        df = pd.DataFrame(datos_dict)
        
        # Configurar columnas según el tipo de reporte
        if tipo_reporte == "Estudiantes":
            columnas_mostrar = ["id", "nombre", "email", "telefono", "genero"]
            config_columnas = {
                "id": st.column_config.NumberColumn("ID", width="small"),
                "nombre": st.column_config.TextColumn("Nombre", width="medium"),
                "email": st.column_config.TextColumn("Email", width="medium"),
                "telefono": st.column_config.TextColumn("Teléfono", width="small"),
                "genero": st.column_config.TextColumn("Género", width="small")
            }
        elif tipo_reporte == "Clases":
            columnas_mostrar = ["id", "nombre", "estilo", "instructor", "precio"]
            config_columnas = {
                "id": st.column_config.NumberColumn("ID", width="small"),
                "nombre": st.column_config.TextColumn("Clase", width="medium"),
                "estilo": st.column_config.TextColumn("Estilo", width="small"),
                "instructor": st.column_config.TextColumn("Instructor", width="medium"),
                "precio": st.column_config.NumberColumn("Precio", format="$%.2f")
            }
        elif tipo_reporte == "Inscripciones":
            columnas_mostrar = ["id", "estudiante", "clase", "fecha", "estado"]
            config_columnas = {
                "id": st.column_config.NumberColumn("ID", width="small"),
                "estudiante": st.column_config.TextColumn("Estudiante", width="medium"),
                "clase": st.column_config.TextColumn("Clase", width="medium"),
                "fecha": st.column_config.TextColumn("Fecha"),
                "estado": st.column_config.TextColumn("Estado", width="small")
            }
        else:  # Pagos
            columnas_mostrar = ["id", "estudiante", "monto", "metodo", "mes", "estado"]
            config_columnas = {
                "id": st.column_config.NumberColumn("ID", width="small"),
                "estudiante": st.column_config.TextColumn("Estudiante", width="medium"),
                "monto": st.column_config.NumberColumn("Monto", format="$%.2f"),
                "metodo": st.column_config.TextColumn("Método", width="small"),
                "mes": st.column_config.TextColumn("Mes", width="medium"),
                "estado": st.column_config.TextColumn("Estado", width="small")
            }
        
        # Filtrar solo las columnas que existen en el DataFrame
        columnas_existentes = [col for col in columnas_mostrar if col in df.columns]
        
        st.dataframe(
            df[columnas_existentes], 
            hide_index=True,
            use_container_width=True,
            column_config={k: v for k, v in config_columnas.items() if k in columnas_existentes}
        )
        
        # --- Métricas del reporte ---
        if tipo_reporte == "Pagos":
            # Calcular total de ingresos con filtros aplicados en BD
            total_ingresos = sum([d.get("monto", 0) for d in datos_dict])
            st.metric("💰 Total de Ingresos (página actual)", f"${total_ingresos:.2f}")
            
        elif tipo_reporte == "Inscripciones":
            activas = len([d for d in datos_dict if d.get("estado") == "Activo"])
            st.metric("📊 Inscripciones Activas (página actual)", activas)
        
        # --- Botón de exportación ---
        if st.button("📥 Exportar Página Actual a CSV"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Descargar CSV",
                data=csv,
                file_name=f"reporte_{tipo_reporte.lower()}_pagina_{pagina}.csv",
                mime="text/csv"
            )
            
        # --- Exportar TODOS los datos con filtros ---
        if st.button("📥 Exportar TODOS los Resultados Filtrados"):
            # Obtener todos los datos con filtros pero sin paginación
            if tipo_reporte == "Estudiantes":
                todos_datos = obtener_estudiantes(
                    busqueda=filtros.get("busqueda", ""),
                    genero=filtros.get("genero", "") if filtros.get("genero") != "Todos" else ""
                )
                todos_dict = [
                    {"id": est[0], "nombre": f"{est[1]} {est[2]}", "email": est[7], 
                     "telefono": est[6] if est[6] else "", "genero": est[4] if est[4] else "N/A"}
                    for est in todos_datos
                ]
            elif tipo_reporte == "Clases":
                todos_datos = obtener_clases(
                    busqueda=filtros.get("busqueda", ""),
                    estilo=filtros.get("estilo", "") if filtros.get("estilo") != "Todos" else "",
                    instructor=filtros.get("instructor", "") if filtros.get("instructor") != "Todos" else ""
                )
                todos_dict = [
                    {"id": clase[0], "nombre": clase[1], "estilo": clase[2], 
                     "instructor": clase[7] if len(clase) > 7 else "N/A", 
                     "precio": float(clase[8]) if len(clase) > 8 and clase[8] else 0}
                    for clase in todos_datos
                ]
            elif tipo_reporte == "Inscripciones":
                todos_datos = obtener_inscripciones(
                    busqueda=filtros.get("busqueda", ""),
                    estado=filtros.get("estado", "") if filtros.get("estado") != "Todos" else ""
                )
                todos_dict = [
                    {"id": insc[0], "estudiante": insc[1], "clase": insc[2], 
                     "fecha": str(insc[3]) if insc[3] else "N/A", "estado": insc[4]}
                    for insc in todos_datos
                ]
            else:  # Pagos
                todos_datos = obtener_pagos(
                    busqueda=filtros.get("busqueda", ""),
                    metodo=filtros.get("metodo", "") if filtros.get("metodo") != "Todos" else "",
                    mes=filtros.get("mes", "") if filtros.get("mes") != "Todos" else ""
                )
                todos_dict = [
                    {"id": pago[0], "estudiante": pago[1], "monto": float(pago[2]) if pago[2] else 0, 
                     "metodo": pago[4], "mes": pago[5], "estado": pago[6]}
                    for pago in todos_datos
                ]
            
            if todos_dict:
                df_completo = pd.DataFrame(todos_dict)
                csv_completo = df_completo.to_csv(index=False)
                st.download_button(
                    label=f"Descargar TODOS ({len(todos_dict)} registros)",
                    data=csv_completo,
                    file_name=f"reporte_completo_{tipo_reporte.lower()}_filtrado.csv",
                    mime="text/csv",
                    key="download_all"
                )
                
    else:
        st.warning("No hay resultados con los filtros aplicados.")
        
    st.caption("ℹ️ Todos los filtros y la paginación se procesan directamente en PostgreSQL para máximo rendimiento.")