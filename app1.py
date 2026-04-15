import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import io
import time

# Configuración de la página
st.set_page_config(page_title="Web Scraper Pro", layout="wide", page_icon="🕷️")

# Estilo personalizado
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    .stDownloadButton>button {
        width: 100%;
        border-radius: 5px;
        background-color: #2196F3;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🕷️ Web Scraper Pro")
st.markdown("Extrae datos de cualquier sitio web de forma sencilla utilizando Streamlit y BeautifulSoup.")

# Input de URL
url = st.text_input("Introduce la URL a analizar:", "https://example.com", placeholder="https://www.ejemplo.com")

if "df_tags" not in st.session_state:
    st.session_state.df_tags = None
if "soup" not in st.session_state:
    st.session_state.soup = None
if "selected_tags" not in st.session_state:
    st.session_state.selected_tags = []

# Botón de análisis
if st.button("Analizar"):
    if not url.startswith("http"):
        st.error("Por favor, introduce una URL válida (que empiece por http o https).")
    else:
        with st.spinner('Analizando sitio web...'):
            try:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Identificar etiquetas y clases que contienen texto
                tags_found = []
                for tag in soup.find_all(True):
                    # Solo nos interesan etiquetas que contengan texto directo y no sean script/style
                    if tag.name not in ['script', 'style', 'head', 'title', 'meta', '[document]']:
                        text = tag.get_text(strip=True)
                        if text:
                            classes = " ".join(tag.get('class', []))
                            tags_found.append({
                                'tag': tag.name,
                                'class': classes,
                                'sample': text[:50] + "..." if len(text) > 50 else text
                            })
                
                if tags_found:
                    df = pd.DataFrame(tags_found)
                    # Agrupar por etiqueta y clase para mostrar opciones únicas
                    df_unique = df.groupby(['tag', 'class']).size().reset_index(name='count')
                    st.session_state.df_tags = df_unique
                    st.session_state.soup = soup
                    st.success(f"¡Análisis completado! Se han encontrado {len(df_unique)} combinaciones de etiquetas/clases.")
                else:
                    st.warning("No se encontraron etiquetas con contenido extraíble.")
            except Exception as e:
                st.error(f"Error al acceder a la URL: {e}")

# Mostrar opciones de selección si hay resultados
if st.session_state.df_tags is not None:
    st.divider()
    st.subheader("Selecciona los datos que quieres extraer:")
    
    selected_indices = []
    
    # Crear una cuadrícula para los checkboxes
    cols = st.columns(3)
    for idx, row in st.session_state.df_tags.iterrows():
        col_idx = idx % 3
        label = f"<{row['tag']}> "
        if row['class']:
            label += f"clase: {row['class']} "
        label += f"({row['count']} elem.)"
        
        with cols[col_idx]:
            if st.checkbox(label, key=f"check_{idx}"):
                selected_indices.append(idx)

    if selected_indices:
        st.divider()
        st.subheader("Vista previa de los datos")
        
        extracted_data = []
        soup = st.session_state.soup
        
        for idx in selected_indices:
            row = st.session_state.df_tags.iloc[idx]
            tag_name = row['tag']
            class_name = row['class']
            
            # Buscar elementos
            if class_name:
                # Buscamos por tag y clase exacta
                elements = soup.find_all(tag_name, class_=class_name)
            else:
                # Buscamos solo por tag (que no tengan clase)
                elements = [el for el in soup.find_all(tag_name) if not el.get('class')]
            
            for el in elements:
                text = el.get_text(strip=True)
                if text:
                    extracted_data.append({
                        'Etiqueta': tag_name,
                        'Clase': class_name,
                        'Contenido': text
                    })
        
        if extracted_data:
            df_final = pd.DataFrame(extracted_data)
            st.dataframe(df_final, use_container_width=True)
            
            st.subheader("Exportar resultados")
            exp_col1, exp_col2, exp_col3 = st.columns(3)
            
            # --- CSV Export ---
            csv = df_final.to_csv(index=False).encode('utf-8')
            exp_col1.download_button(
                label="📥 Descargar CSV",
                data=csv,
                file_name='datos_scraped.csv',
                mime='text/csv',
            )
            
            # --- Excel Export ---
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df_final.to_excel(writer, index=False, sheet_name='ScrapedData')
            excel_data = output.getvalue()
            exp_col2.download_button(
                label="📥 Descargar Excel",
                data=excel_data,
                file_name='datos_scraped.xlsx',
                mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            
            # --- Text Export ---
            text_str = ""
            for _, row in df_final.iterrows():
                text_str += f"[{row['Etiqueta']}.{row['Clase']}] {row['Contenido']}\n"
            
            exp_col3.download_button(
                label="📥 Descargar Texto",
                data=text_str,
                file_name='datos_scraped.txt',
                mime='text/plain'
            )
        else:
            st.info("Selecciona alguna etiqueta para ver los datos.")
else:
    st.info("Introduce una URL y pulsa 'Analizar' para comenzar.")
