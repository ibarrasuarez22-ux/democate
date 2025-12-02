import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os

# --- 1. CONFIGURACIÓN INICIAL DE LA PÁGINA ---
st.set_page_config(
    page_title="Tablero PMD Catemaco 2025-2030",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# --- 2. ESTILOS CSS (PERSONALIZACIÓN VISUAL) ---
st.markdown("""
    <style>
    /* Tipografía Institucional */
    .big-font { font-size:20px !important; font-weight: bold; color: #2C3E50;}
    
    /* Cajas de Métricas */
    .metric-box { 
        border-left: 5px solid #2E86C1; 
        padding: 15px; 
        background-color: #f8f9fa; 
        margin-bottom: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    /* Footer Fijo */
    .footer-container {
        margin-top: 50px;
        padding: 20px;
        background-color: #f1f1f1;
        border-top: 1px solid #e9ecef;
        text-align: center;
        color: #6c757d;
        font-size: 12px;
    }
    
    /* Ocultar el pie de página de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    </style>
    """, unsafe_allow_html=True)

# --- 3. FUNCIÓN DE CARGA DE DATOS (CON CACHÉ SEGURO) ---
@st.cache_data
def get_data_from_excel(file_name):
    """Carga y procesa el archivo Excel. Detiene la ejecución si hay un error fatal."""
    
    try:
        try:
            # Intenta leer la hoja específica
            df = pd.read_excel(file_name, sheet_name='DETALLE INTEGRADO', header=2)
        except ValueError:
            # Si la hoja 'DETALLE INTEGRADO' no existe, intenta leer la primera hoja
            df = pd.read_excel(file_name, header=2)
        
    except FileNotFoundError:
        st.error(f"❌ Error FATAL: No se encuentra el archivo '{file_name}'.")
        st.info("Asegúrate de que el archivo esté en la misma carpeta.")
        st.stop()
        
    except ImportError:
        st.error("❌ Error FATAL: Falta la librería 'openpyxl'.")
        st.info("Por favor, ejecuta en tu terminal: `pip install openpyxl`.")
        st.stop()
        
    except Exception as e:
        st.error(f"❌ Error desconocido al procesar el Excel: {e}")
        st.info("Revisa la estructura o el nombre de las columnas en tu archivo.")
        st.stop()

    # --- LIMPIEZA Y PROCESAMIENTO ---
    df.columns = df.columns.str.strip()
    cols_clave = ['EJE RECTOR', 'Objetivo', 'Estrategia']
    existing_cols = [c for c in cols_clave if c in df.columns]
    
    if not existing_cols:
        st.error("❌ El archivo Excel no contiene las columnas clave (EJE RECTOR, Objetivo, Estrategia).")
        st.stop()

    df[existing_cols] = df[existing_cols].ffill()
    
    def asignar_area(row):
        texto = str(row.get('Objetivo', '')) + " " + str(row.get('Estrategia', ''))
        texto = texto.lower()
        if 'mujer' in texto or 'familia' in texto or 'vulnerable' in texto: return "DIF Municipal / Inst. Mujer"
        if 'educa' in texto or 'escuela' in texto: return "Dir. Educación"
        if 'salud' in texto: return "Dir. Salud"
        if 'bonos' in texto or 'financiar' in texto or 'inversión' in texto: return "Tesorería / Desarrollo Económico"
        return "Secretaría del Ayuntamiento"
    
    df['Area_Responsable'] = df.apply(asignar_area, axis=1)
    
    # SIMULACIÓN DE DATOS (Si no están en el Excel)
    if 'Avance_Actual' not in df.columns:
        np.random.seed(2025)
        df['Meta'] = 100
        df['Avance_Actual'] = np.random.randint(15, 100, size=len(df))
        df['Estado'] = np.random.choice(['Borrador', 'En Revisión', 'Validado'], size=len(df), p=[0.2, 0.3, 0.5])
    
    df['Meta'] = df['Meta'].replace(0, 1)
    df['Cumplimiento_Pct'] = (df['Avance_Actual'] / df['Meta']) * 100
    df['Semaforo'] = df['Cumplimiento_Pct'].apply(lambda x: 'Crítico' if x < 60 else ('Riesgo' if x < 90 else 'Óptimo'))
    
    return df

FILE_NAME = 'EJE 3.xlsx'
df = get_data_from_excel(FILE_NAME)

# --- 4. CABECERA ---
def render_header_dashboard():
    col_logo, col_texto = st.columns([1, 5])
    with col_logo:
        if os.path.exists("catemaco_logo.jpeg"):
            st.image("catemaco_logo.jpeg", width=140)
        else:
            st.markdown("<h1 style='color:#1a1a1a;'>AYUNTAMIENTO</h1>", unsafe_allow_html=True)
    with col_texto:
        st.markdown("<h1 style='margin-bottom:0; color:#1a1a1a;'>H. Ayuntamiento de Catemaco, Ver.</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='margin-top:0; color:#555;'>Sistema de Seguimiento al Plan Municipal de Desarrollo</h3>", unsafe_allow_html=True)


render_header_dashboard()
st.markdown("---")

# --- 5. BARRA LATERAL (NAVEGACIÓN POR ROL) ---
st.sidebar.markdown("## ⚙️ Panel de Control")
rol = st.sidebar.selectbox("Selecciona tu Perfil:",
                     ["Alcalde / Dir. Planeación",
                      "Jefe de Área (Validador)",
                      "Operativo (Capturista)"])

st.sidebar.markdown(f"**Rol Seleccionado:** {rol}")

# Selección de área (Aplica solo a Validador y Operativo)
area_filtro = "Todas"
if rol != "Alcalde / Dir. Planeación":
    areas_disponibles = sorted(df['Area_Responsable'].unique())
    area_filtro = st.sidebar.selectbox("Tu Área:", areas_disponibles)

st.sidebar.divider()
st.sidebar.info("📅 Ejercicio: 2025\n\n📌 Eje 3: Bienestar y Equidad")


# ==========================================
#   VISTA 1: ALTA DIRECCIÓN (ALCALDE)
# ==========================================
if rol == "Alcalde / Dir. Planeación":
    st.markdown("### 🔭 Tablero Estratégico de Mando")
    
    # --- KPIs SUPERIORES ---
    c1, c2, c3, c4 = st.columns(4)
    promedio = df['Cumplimiento_Pct'].mean()
    pendientes = len(df[df['Estado'] != 'Validado'])
    
    c1.metric("Cumplimiento Global", f"{promedio:.1f}%", delta=f"{promedio-100:.1f}%")
    c2.metric("Líneas de Acción", len(df))
    c3.metric("Acciones Validadas", len(df[df['Estado'] == 'Validado']))
    c4.metric("Atención Requerida", pendientes, delta_color="inverse")
    
    st.markdown("---")
    
    # --- VISUALIZACIÓN PRINCIPAL (TREEMAP) ---
    st.subheader("🗺️ Mapa de Calor del Desarrollo Municipal")
    
    if 'Objetivo' in df.columns:
        colores_semaforo = {'Crítico': '#E74C3C', 'Riesgo': '#F1C40F', 'Óptimo': '#2ECC71'}
        
        fig_tree = px.treemap(
            df,
            path=['EJE RECTOR', 'Objetivo', 'Estrategia'],
            values='Cumplimiento_Pct',
            color='Semaforo',
            color_discrete_map=colores_semaforo,
            custom_data=['Cumplimiento_Pct', 'Area_Responsable']
        )
        
        fig_tree.update_traces(
            textinfo="label+value",
            hovertemplate='<b>%{label}</b><br>Avance: %{customdata[0]:.1f}%<br>Resp: %{customdata[1]}'
        )
        fig_tree.update_layout(margin=dict(t=0, l=0, r=0, b=0), height=550)
        st.plotly_chart(fig_tree, use_container_width=True)
    
    else:
        st.warning("No se detectó la estructura jerárquica.")

    # --- TABLA DE ALERTAS ---
    st.markdown("### 🚨 Alertas de Gestión")
    criticos = df[df['Cumplimiento_Pct'] < 60][['Estrategia', 'Línea de Acción', 'Area_Responsable', 'Avance_Actual']]
    
    if not criticos.empty:
        st.error(f"Se detectaron {len(criticos)} estrategias en nivel CRÍTICO (<60%)")
        st.dataframe(criticos, use_container_width=True)
    else:
        st.success("¡Excelente gestión! No hay focos rojos activos.")

# ==========================================
#   VISTA 2: JEFE DE ÁREA (VALIDADOR)
# ==========================================
elif rol == "Jefe de Área (Validador)":
    st.markdown(f"### ✅ Panel de Validación: {area_filtro}")
    
    df_area = df[df['Area_Responsable'] == area_filtro]
    por_validar = df_area[df['Estado'] == 'En Revisión']
    
    col_kpi1, col_kpi2 = st.columns(2)
    col_kpi1.metric("Total a mi cargo", len(df_area))
    col_kpi2.metric("Pendientes de Firma", len(por_validar), delta_color="inverse")
    
    st.markdown("---")
    
    if not por_validar.empty:
        st.write("A continuación, las capturas enviadas por tus operativos:")
        for i, row in por_validar.iterrows():
            with st.expander(f"📝 {row['Línea de Acción']} (Reportado: {row['Avance_Actual']}%)", expanded=True):
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(f"**Estrategia:** {row['Estrategia']}")
                    st.markdown(f"**Indicador:** {row['Indicador']}")
                    st.info("📎 Evidencia: [Documento_Adjunto.pdf] (Simulado)")
                with c2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("✅ APROBAR", key=f"apr_{i}", use_container_width=True):
                        st.toast("Indicador Validado y enviado a Tablero Central.")
                    if st.button("❌ RECHAZAR", key=f"rec_{i}", use_container_width=True):
                        st.toast("Devuelto al operativo con observaciones.")
    else:
        st.success("🎉 ¡Bandeja limpia! No tienes validaciones pendientes.")

# ==========================================
#   VISTA 3: OPERATIVO (CAPTURISTA)
# ==========================================
elif rol == "Operativo (Capturista)":
    st.markdown(f"### 📝 Captura de Avances: {area_filtro}")
    
    df_ops = df[df['Area_Responsable'] == area_filtro]
    
    if not df_ops.empty:
        opciones = df_ops['Línea de Acción'].unique()
        accion_sel = st.selectbox("1. Selecciona la Línea de Acción a reportar:", opciones)
        datos = df_ops[df_ops['Línea de Acción'] == accion_sel].iloc[0]
        
        st.markdown(f"""
        <div class="metric-box">
            <strong>Estrategia Madre:</strong> {datos['Estrategia']}<br>
            <strong>Meta Anual:</strong> {datos['Meta']} | <strong>Medida:</strong> Porcentaje
        </div>
        """, unsafe_allow_html=True)
        
        # --- FORMULARIO VERTICAL ROBUSTO ---
        with st.form("form_captura", clear_on_submit=False):
            st.markdown("#### Reporte del Periodo")
            
            nuevo_valor = st.number_input(
                "Ingresa el valor alcanzado:",
                min_value=0,
                value=int(datos['Avance_Actual'])
            )
            
            st.markdown("#### Evidencia")
            st.caption("Es obligatorio subir evidencia documental (PDF o Foto).")
            
            archivo = st.file_uploader("Adjuntar PDF o FOTO:", type=['pdf', 'jpg', 'png', 'jpeg'])
            
            if archivo:
                st.success(f"Archivo cargado: {archivo.name}")
            
            obs = st.text_area("Observaciones o notas para tu jefe:")
            
            st.markdown("---")
            submitted = st.form_submit_button("💾 GUARDAR Y ENVIAR", type="primary")
            
            if submitted:
                if archivo is None:
                    st.error("⚠️ Debes adjuntar evidencia antes de guardar.")
                else:
                    st.balloons()
                    st.success(f"✅ Información guardada correctamente. Avance de {nuevo_valor} enviado a validación.")
        
    else:
        st.warning("⚠️ No se encontraron indicadores asignados a tu área. Contacta a Planeación.")

# --- 7. FOOTER LEGAL (INTEGRAL 360) ---
st.markdown("""
<div class="footer-container">
    <p><strong>SISTEMA INTEGRAL DE GOBERNANZA MUNICIPAL (SIGM) v1.2</strong></p>
    <p>Desarrollado para el H. Ayuntamiento de Catemaco, Ver. por <strong>Integral 360 Soluciones Tecnológicas</strong>.</p>
    <p style="font-style: italic; margin-top: 10px;">
        "La información contenida en este sistema es de carácter oficial y su uso está regulado por la 
        Ley General de Responsabilidades Administrativas."
    </p>
    <p>© 2025 Integral 360. Todos los derechos reservados.</p>
</div>
""", unsafe_allow_html=True)
