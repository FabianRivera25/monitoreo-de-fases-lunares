# ========================================
# MONITOREO DE FASES LUNARES PARA LA PESCA
# Con Navegación y Layouts
# ========================================

import streamlit as st
import requests
import pandas as pd
import altair as alt
import datetime
import math

# ===== CONFIGURACIÓN DE LA PÁGINA =====
st.set_page_config(page_title='NicaPesca Lunar', layout='wide', page_icon='🎣')

# ===== INICIALIZAR SESSION STATE =====
# Mantener el estado de la página actual entre rerenderizados
if 'pagina' not in st.session_state:
    st.session_state.pagina = 'Inicio'

# ===== SIDEBAR - MENÚ DE NAVEGACIÓN =====
st.sidebar.title('🎣 NicaPesca Lunar')
st.sidebar.write('Menú de Navegación')
st.sidebar.divider()

# Botones de navegación en el sidebar
if st.sidebar.button('Inicio', use_container_width=True):
    st.session_state.pagina = 'Inicio'

if st.sidebar.button('Fases Lunares', use_container_width=True):
    st.session_state.pagina = 'Info'

if st.sidebar.button('Mapas de Pesca', use_container_width=True):
    st.session_state.pagina = 'Videojuegos'

if st.sidebar.button('Mareas', use_container_width=True):
    st.session_state.pagina = 'Manga'

st.sidebar.divider()
st.sidebar.text('Navegación activa')
st.sidebar.info(f'Página actual: {st.session_state.pagina}')

# ===== FUNCIONES DE FASE LUNAR =====
def calcular_fase_lunar(fecha):
    luna_nueva_base = datetime.datetime(2000, 1, 6, 18, 14, tzinfo=datetime.timezone.utc)
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=datetime.timezone.utc)
    
    dias = (fecha - luna_nueva_base).total_seconds() / (60 * 60 * 24)
    ciclo_lunar = 29.53058867
    fase = dias % ciclo_lunar
    
    # Porcentaje de iluminación (0 a 100)
    iluminacion = 50 * (1 - math.cos(2 * math.pi * fase / ciclo_lunar))
    
    # Determinar nombre de la fase
    if fase < 1 or fase > 28.5: nombre, icono = "Luna Nueva", "🌑"
    elif fase < 6.5: nombre, icono = "Luna Creciente", "🌒"
    elif fase < 8.5: nombre, icono = "Cuarto Creciente", "🌓"
    elif fase < 13.5: nombre, icono = "Luna Gibosa Creciente", "🌔"
    elif fase < 16: nombre, icono = "Luna Llena", "🌕"
    elif fase < 21: nombre, icono = "Luna Gibosa Menguante", "🌖"
    elif fase < 23.5: nombre, icono = "Cuarto Menguante", "🌗"
    else: nombre, icono = "Luna Menguante", "🌘"
    
    return nombre, icono, iluminacion

def calidad_pesca(iluminacion):
    # Lógica simple: Días cercanos a luna nueva (baja luz) o luna llena (alta luz) son buenos
    if iluminacion < 15 or iluminacion > 85:
        return "Excelente 🎣"
    elif 15 <= iluminacion <= 30 or 70 <= iluminacion <= 85:
        return "Buena 🐟"
    else:
        return "Regular 🌊"

# ===== CONTENIDO SEGÚN LA PÁGINA SELECCIONADA =====

if st.session_state.pagina == 'Inicio':
    # PÁGINA DE INICIO
    st.title('Bienvenido a NicaPesca Lunar 🇳🇮🎣')
    st.header('Tu herramienta para el monitoreo de fases lunares y pesca en Nicaragua')

    # Descripción en columnas
    col1, col2 = st.columns(2)

    with col1:
        st.subheader('Nuestra Misión')
        st.write("""
        Ofrecer a los pescadores nicaragüenses una plataforma sencilla para consultar
        la fase lunar y su visibilidad. La luna influye directamente en las mareas y 
        el comportamiento de los peces, siendo clave para una buena jornada de pesca.
        """)

    with col2:
        st.subheader('Lo Que Ofrecemos')
        st.write('- 🌑 Monitoreo de fases lunares actuales')
        st.write('- 📈 Gráficos de visibilidad de la luna')
        st.write('- 📅 Pronóstico lunar para los próximos 7 días')
        st.write('- 🇳🇮 Búsqueda por municipios y departamentos de Nicaragua')

    st.divider()

    # Destacado
    st.subheader('Importancia de la Luna en la Pesca')
    st.write('La luna llena y la luna nueva generan las "mareas vivas", provocando mayor movimiento en el agua y mayor actividad de los peces. Planifica tus salidas según el ciclo lunar para maximizar tus capturas.')
    st.image('https://images.unsplash.com/photo-1506501139174-099022df5260?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80', use_container_width=True)

elif st.session_state.pagina == 'Info':
    # PÁGINA DE CONSULTA LUNAR
    st.title('Consulta Lunar por Municipio')

    # Tabs para categorías
    tab1, tab2, tab3 = st.tabs(['Fase Lunar Actual', 'Pronóstico Lunar', 'Metodología'])

    with tab1:
        st.subheader('🔍 Buscar en Nicaragua')
        
        ciudad_input = st.text_input('Ingrese el nombre de un municipio o departamento (Ej. Managua, San Juan del Sur, Bluefields):')
        
        if st.button('Buscar Datos Lunares'):
            if ciudad_input:
                try:
                    # 1. Obtener coordenadas con Geocoding API
                    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={ciudad_input}&count=10&language=es&format=json"
                    geo_response = requests.get(geo_url)
                    
                    if geo_response.status_code == 200:
                        geo_data = geo_response.json()
                        resultados = geo_data.get('results', [])
                        
                        # Filtrar solo resultados de Nicaragua (NI)
                        resultados_ni = [r for r in resultados if r.get('country_code') == 'NI']
                        
                        if resultados_ni:
                            lugar = resultados_ni[0]
                            nombre_lugar = lugar['name']
                            admin1 = lugar.get('admin1', 'Nicaragua')
                            
                            st.success(f"Mostrando datos lunares para: **{nombre_lugar}, {admin1}**")
                            
                            # Calcular fase actual
                            hoy = datetime.datetime.now()
                            nombre_fase, icono, iluminacion = calcular_fase_lunar(hoy)
                            pesca = calidad_pesca(iluminacion)
                            
                            # Mostrar datos en columnas
                            col_a, col_b, col_c = st.columns(3)
                            col_a.metric(label="Fase Actual", value=f"{nombre_fase}", delta=icono, delta_color="off")
                            col_b.metric(label="Visibilidad (Iluminación)", value=f"{iluminacion:.1f} %")
                            col_c.metric(label="Calidad para la Pesca", value=f"{pesca}")
                            
                            # Guardar estado para el tab 2
                            st.session_state.lugar_actual = nombre_lugar
                            st.session_state.busqueda_realizada = True
                            
                        else:
                            st.warning(f"No se encontró '{ciudad_input}' en Nicaragua. Intente con otro nombre.")
                    else:
                        st.error("Error al acceder al servicio de búsqueda.")
                except Exception as e:
                    st.error(f"Se produjo un error: {e}")
            else:
                st.warning("Por favor, ingrese un lugar para buscar.")

    with tab2:
        st.subheader('📅 Pronóstico de Visibilidad Lunar (7 días)')
        
        if st.session_state.get('busqueda_realizada'):
            st.write(f"Pronóstico para: **{st.session_state.lugar_actual}**")
            
            fechas = []
            iluminaciones = []
            nombres_fases = []
            iconos = []
            
            hoy = datetime.datetime.now()
            
            for i in range(7):
                fecha_dia = hoy + datetime.timedelta(days=i)
                nombre, icono, illum = calcular_fase_lunar(fecha_dia)
                
                fecha_str = fecha_dia.strftime('%Y-%m-%d')
                fechas.append(fecha_str)
                iluminaciones.append(round(illum, 1))
                nombres_fases.append(nombre)
                iconos.append(icono)
            
            # Crear grid para los 7 días
            cols = st.columns(7)
            for i in range(7):
                with cols[i]:
                    st.write(f"**{fechas[i][-5:]}**")
                    st.subheader(iconos[i])
                    st.write(f"{iluminaciones[i]}%")
            
            st.divider()
            st.subheader("🌖 Gráfico de Visibilidad de la Luna (%)")
            
            # Crear gráfico de estadísticas con Altair
            df_luna = pd.DataFrame({
                'Fecha': fechas,
                'Visibilidad (%)': iluminaciones
            })
            df_luna['Etiqueta'] = df_luna['Visibilidad (%)'].astype(str) + '%'
            
            bars = alt.Chart(df_luna).mark_bar(color='#E1E5F2').encode(
                x=alt.X('Fecha:N', sort=None, title='Fecha', axis=alt.Axis(labelAngle=-45)),
                y=alt.Y('Visibilidad (%):Q', scale=alt.Scale(domain=[0, 100]), title='Visibilidad (%)')
            )
            
            text = bars.mark_text(
                align='center',
                baseline='bottom',
                dy=-5,
                color='black' # Changed to black to ensure visibility if background isn't dark
            ).encode(
                text=alt.Text('Etiqueta:N')
            )
            
            chart = (bars + text).properties(height=350)
            
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("Realice una búsqueda en la pestaña 'Fase Lunar Actual' para ver el pronóstico.")

    with tab3:
        st.subheader('Acerca de los datos')
        col1, col2 = st.columns(2)

        with col1:
            st.write('Fases Lunares')
            st.write('Cálculo Astronómico')
            st.write('🌕')
            with st.expander('Ver detalles'):
                st.write('La visibilidad y fase de la luna se calculan matemáticamente utilizando el ciclo sinódico lunar de 29.53 días, partiendo de una luna nueva base conocida.')

        with col2:
            st.write('Geocoding')
            st.write('Identificación de ubicaciones')
            st.image('https://cdn-icons-png.flaticon.com/512/854/854878.png', width=150)
            with st.expander('Ver detalles'):
                st.write('Se utiliza la API de Geocoding de Open-Meteo para ubicar geográficamente el municipio o departamento consultado dentro de Nicaragua.')

elif st.session_state.pagina == 'Videojuegos':
        st.title('Mapas de Pesca')
        st.write('Visualización de zonas costeras y lagos')
        st.info('Próximamente integración con mapas interactivos...')

elif st.session_state.pagina == 'Manga':
        st.title('Mareas')
        st.write('Información de mareas altas y bajas')
        st.info('Próximamente datos detallados de mareas para el pacífico y caribe de Nicaragua.')

# ===== PIE DE PÁGINA =====
st.divider()
st.text('NicaPesca Lunar - 2026')
st.text('Cálculos locales y Geocoding por Open-Meteo API')