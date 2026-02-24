import streamlit as st
import sqlite3
from datetime import datetime
from streamlit_autorefresh import st_autorefresh
from streamlit_option_menu import option_menu

# 1. Configuración de la página
st.set_page_config(page_title="TechNews Pro", page_icon="🤖", layout="wide")
st_autorefresh(interval=60000, key="datarefresh") 

# Obtener la fecha de hoy en formato AAAA-MM-DD
hoy = datetime.now().strftime('%Y-%m-%d')

# 2. Inyección de CSS Personalizado
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    .etiqueta-importante {
        background-color: #ffc107;
        color: #000;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 12px;
        display: inline-block;
        margin-bottom: 10px;
    }
    .etiqueta-ia {
        background-color: #6f42c1;
        color: white;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 12px;
        display: inline-block;
        margin-bottom: 10px;
        margin-left: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Funciones de Base de Datos
def cambiar_estado(id_noticia, nuevo_estado):
    conn = sqlite3.connect('noticias.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE noticias SET estado=? WHERE id=?", (nuevo_estado, id_noticia))
    conn.commit()
    conn.close()

def cambiar_importancia(id_noticia, valor):
    conn = sqlite3.connect('noticias.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE noticias SET importante=? WHERE id=?", (valor, id_noticia))
    conn.commit()
    conn.close()

# 4. Diseño del Menú Lateral Premium
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #0078D7;'>🤖 TechNews Pro</h2>", unsafe_allow_html=True)
    st.write("")
    
    # Nuevo Menú con la opción "Pasadas"
    menu = option_menu(
        menu_title=None,
        options=["De Hoy", "Pasadas", "Importantes", "Archivo"], 
        icons=["sun", "clock-history", "star-fill", "archive-fill"], 
        menu_icon="cast", 
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#0078D7", "font-size": "18px"}, 
            "nav-link": {"font-size": "16px", "text-align": "left", "margin":"0px"},
            "nav-link-selected": {"background-color": "#0078D7", "color": "white"},
        }
    )
    st.divider()
    st.info("🤖 IA, Tecnología y Software.")
    st.caption(f"📅 Fecha actual: {hoy}")

# 5. Consultas a la base de datos dividiendo por FECHA
conn = sqlite3.connect('noticias.db')
cursor = conn.cursor()

if menu == "De Hoy":
    st.markdown("<h2>☀️ Noticias de Hoy</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: gray;'>Las noticias más frescas de las últimas horas.</p>", unsafe_allow_html=True)
    # Filtra usando LIKE para buscar las que empiecen con la fecha de hoy
    cursor.execute("SELECT id, titulo, descripcion, url, imagen_url, fecha_publicacion, importante FROM noticias WHERE estado='reciente' AND fecha_publicacion LIKE ? ORDER BY fecha_publicacion DESC", (f"{hoy}%",))

elif menu == "Pasadas":
    st.markdown("<h2>⏳ Noticias Pasadas</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: gray;'>Noticias de días anteriores que aún no has revisado.</p>", unsafe_allow_html=True)
    # Filtra usando NOT LIKE para buscar las que NO sean de hoy
    cursor.execute("SELECT id, titulo, descripcion, url, imagen_url, fecha_publicacion, importante FROM noticias WHERE estado='reciente' AND fecha_publicacion NOT LIKE ? ORDER BY fecha_publicacion DESC", (f"{hoy}%",))

elif menu == "Importantes":
    st.markdown("<h2>⭐ Tus Favoritas</h2>", unsafe_allow_html=True)
    cursor.execute("SELECT id, titulo, descripcion, url, imagen_url, fecha_publicacion, importante FROM noticias WHERE importante=1 ORDER BY fecha_publicacion DESC")

elif menu == "Archivo":
    st.markdown("<h2>🗄️ Archivo de Revisadas</h2>", unsafe_allow_html=True)
    cursor.execute("SELECT id, titulo, descripcion, url, imagen_url, fecha_publicacion, importante FROM noticias WHERE estado='revisada' ORDER BY fecha_publicacion DESC")

noticias = cursor.fetchall()
conn.close()

# 6. Visualización de las Tarjetas
st.write("") 

if noticias:
    col1, col2, col3 = st.columns(3)
    
    for i, noticia in enumerate(noticias):
        id_noticia, titulo, descripcion, url, imagen_url, fecha, es_importante = noticia
        columna_actual = [col1, col2, col3][i % 3]
        
        with columna_actual:
            with st.container(border=True):
                # Etiquetas
                if es_importante == 1:
                    st.markdown('<span class="etiqueta-importante">⭐ IMPORTANTE</span>', unsafe_allow_html=True)
                
                # Resaltar visualmente si menciona Inteligencia Artificial o IA
                if titulo and ("inteligencia artificial" in titulo.lower() or " ia " in titulo.lower() or " ai " in titulo.lower()):
                     st.markdown('<span class="etiqueta-ia">🤖 IA</span>', unsafe_allow_html=True)
                
                # Imagen
                if imagen_url and imagen_url != "None":
                    try:
                        st.image(imagen_url, use_container_width=True)
                    except:
                        pass
                
                # Título
                st.markdown(f"<h4>{titulo}</h4>", unsafe_allow_html=True)
                
                # Fecha
                st.markdown(f"<p style='font-size: 12px; color: #888;'>📅 {fecha[:10] if fecha else 'Reciente'}</p>", unsafe_allow_html=True)
                
                # Botón Leer
                st.link_button("🌐 Leer artículo", url, use_container_width=True)
                
                # Botones de Acción
                btn_col1, btn_col2 = st.columns(2)
                
                with btn_col1:
                    if es_importante == 0:
                        if st.button("⭐ Destacar", key=f"imp_{id_noticia}", use_container_width=True):
                            cambiar_importancia(id_noticia, 1)
                            st.rerun()
                    else:
                        if st.button("❌ Quitar", key=f"noimp_{id_noticia}", use_container_width=True):
                            cambiar_importancia(id_noticia, 0)
                            st.rerun()
                
                with btn_col2:
                    if menu in ["De Hoy", "Pasadas", "Importantes"]:
                        if st.button("✔️ Revisada", key=f"rev_{id_noticia}", use_container_width=True):
                            cambiar_estado(id_noticia, 'revisada')
                            st.rerun()
                    elif menu == "Archivo":
                        if st.button("🔄 Restaurar", key=f"rest_{id_noticia}", use_container_width=True):
                            cambiar_estado(id_noticia, 'reciente')
                            st.rerun()
else:
    st.info(f"No hay noticias en la sección '{menu}' en este momento.")