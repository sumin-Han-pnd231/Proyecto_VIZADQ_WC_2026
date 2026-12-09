import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from pathlib import Path

st.set_page_config(page_title="WC 2026 - Bloque 2 - Analísis de Ventanas de Partidos", layout="wide")
st.title("2026 World Cup Análisis: Ventana de Partidos")

@st.cache_data
def load_data():
    repo_root = Path(__file__).resolve().parent.parent
    data_dir = repo_root / "datos" / "procesado"
    
    eventos = pd.read_excel(data_dir / "eventosWC26.xlsx")
    jugadores = pd.read_excel(data_dir / "jugadoresWC26.xlsx")
    partidos = pd.read_excel(data_dir / "partidosWC26.xlsx")
    return eventos, jugadores, partidos

eventos, jugadores, partidos = load_data()

eventos['minuto_evento'] = pd.to_numeric(eventos['minuto_evento'], errors='coerce').fillna(0)

eventos_full = eventos.merge(
    partidos[['index_partido', 'ronda', 'seleccion_local', 'seleccion_visitante']], 
    on='index_partido', 
    how='left'
)

#TIMELINE DE EVENTOS POR PARTIDO
st.header("1. Timeline de Eventos de Partidos")

partido_opcion = partidos.apply(
    lambda r: f"Match {r['index_partido']}: {r['seleccion_local']} vs {r['seleccion_visitante']} ({r['ronda']})", axis=1
)
partido_select_str = st.selectbox("Seleccione Partido", partido_opcion)
partido_select_id = int(partido_select_str.split(":")[0].replace("Match ", "").replace("Partido ", ""))

#Filtrar eventos para el partido seleccionado
eventos_partido = eventos_full[eventos_full['index_partido'] == partido_select_id].copy()

event_colors = {
    "Goal": "#2ECC71",
    "Assist": "#3498DB",
    "Yellow Card": "#F1C40F",
    "Red Card": "#E74C3C",
    "VAR Review": "#FF6CDA",
    "Penalty Shootout Goal": "#E67E22",
    "Penalty Shootout Miss": "#8E12DB",
}

if eventos_partido.empty:
    st.info("No hubo eventos para este partido.")
else:
    fig_timeline = px.strip(
        eventos_partido,
        x='minuto_evento',
        y='tipo_evento',
        color='tipo_evento',
        color_discrete_map=event_colors,
        hover_data=['nombre_jugador', 'seleccion_evento', 'minuto_evento'],
        title=f"Timeline Eventos - {partido_select_str}",
        labels={'minuto_evento': 'Minuto del Partido', 'tipo_evento': 'Tipo de Evento'},
        orientation='h'
    )
    fig_timeline.update_traces(marker=dict(size=14, symbol='square'))
    fig_timeline.update_layout(xaxis=dict(range=[0, 125], dtick=15), height=400)
    st.plotly_chart(fig_timeline, use_container_width=True)


#MAPA DE CALOR DE DENSIDAD DE EVENTOS POR VENTANA DE TIEMPO
st.header("2. Mapa de calor de densidad de eventos en intervalos de tiempo")

col_filtro1, col_filtro2 = st.columns(2)
with col_filtro1:
    rondas_select = st.multiselect(
        "Filtrar por Ronda", 
        options=eventos_full['ronda'].dropna().unique(), 
        default=eventos_full['ronda'].dropna().unique()
    )
with col_filtro2:
    eventos_select = st.multiselect(
        "Filtrar por Tipo de Evento", 
        options=eventos_full['tipo_evento'].dropna().unique(), 
        default=eventos_full['tipo_evento'].dropna().unique()
    )

#Filtrar dataset
df_densidad = eventos_full[
    (eventos_full['ronda'].isin(rondas_select)) & 
    (eventos_full['tipo_evento'].isin(eventos_select))
].copy()

# Crear intervalos de 15min
bins = [0, 15, 30, 45, 60, 75, 90, 105, 120, 135]
labels = ['1-15\'', '16-30\'', '31-45\' (1H)', '46-60\'', '61-75\'', '76-90\' (2H)', '91-105\' (ET1)', '106-120\' (ET2)', '120+\'']
df_densidad['intervalo'] = pd.cut(df_densidad['minuto_evento'], bins=bins, labels=labels, right=True)

# Aggregation matrix for Heatmap
heatmap_data = df_densidad.groupby(['tipo_evento', 'intervalo'], observed=False).size().unstack(fill_value=0)

fig_heatmap = px.imshow(
    heatmap_data,
    labels=dict(x="Intervalo de Tiempo", y="Tipo de Evento", color="Cantidad de Eventos"),
    x=heatmap_data.columns,
    y=heatmap_data.index,
    color_continuous_scale="Viridis",
    aspect="auto",
    title="Concentración de Eventos a Través de Ventanas de Tiempo"
)
st.plotly_chart(fig_heatmap, use_container_width=True)



# Distribución de Eventos por Equipo Nacional
st.header("3. Eventos por Equipo Nacional (A Favor vs. En Contra)")

#Extraer todos los equipos  
equipos = sorted(list(set(partidos['seleccion_local'].unique()).union(set(partidos['seleccion_visitante'].unique()))))
equipo_select = st.selectbox("Seleccionar Equipo", equipos)

#Eventos con relacion al equipo seleccionado
partidos_equipo = partidos[(partidos['seleccion_local'] == equipo_select) | (partidos['seleccion_visitante'] == equipo_select)]['index_partido']
eventos_equipo = eventos_full[eventos_full['index_partido'].isin(partidos_equipo)].copy()

# A favor o En Contra?
def classificar_evento(row):
    if row['seleccion_evento'] == equipo_select:
        return f"{row['tipo_evento']} (A Favor)"
    else:
        return f"{row['tipo_evento']} (En Contra)"

if not eventos_equipo.empty:
    eventos_equipo['evento_label'] = eventos_equipo.apply(classificar_evento, axis=1)
    evento_counts = eventos_equipo['evento_label'].value_counts().reset_index()
    evento_counts.columns = ['Evento', 'Count']

    fig_pie = px.pie(
        evento_counts,
        values='Count',
        names='Evento',
        color_discrete_map={'Goal (A Favor)': '#2ECC71', 'Goal (En Contra)': '#E74C3C', 
                            'Assist (A Favor)': "#115C8F", 'Assist (En Contra)': '#F79205', 
                            'Yellow Card (A Favor)': '#F1C40F', 'Yellow Card (En Contra)': "#E05B5B", 
                            'Red Card (A Favor)': '#AA0000', 'Red Card (En Contra)': "#540453",
                            'VAR Review (A Favor)': '#FF6CDA', 'VAR Review (En Contra)': "#69385D",
                            'Penalty Shootout Goal (A Favor)': "#125308", 'Penalty Shootout Goal (En Contra)': "#90CEE0",
                            'Penalty Shootout Miss (A Favor)': "#18009E", 'Penalty Shootout Miss (En Contra)': "#52FEE2"},
        title=f"Distribución de todos los eventos para {equipo_select} (A Favor vs En Contra)",
        hole=0.25
    )
    fig_pie.update_traces(textinfo='percent+label')
    st.plotly_chart(fig_pie, use_container_width=True)
else:
    st.info(f"No events found for {equipo_select}.")


st.header("WC 2026 - Bloque 2 - Analísis de Rendimiento de Jugadores Clave")

#Asegurar que todo sea numerica y limpio
jugadores['valor_mercado'] = pd.to_numeric(jugadores['valor_mercado'], errors='coerce').fillna(0)
jugadores['goles'] = pd.to_numeric(jugadores['goles'], errors='coerce').fillna(0)
jugadores['asistencias'] = pd.to_numeric(jugadores['asistencias'], errors='coerce').fillna(0)
jugadores['minutos_jugados'] = pd.to_numeric(jugadores['minutos_jugados'], errors='coerce').fillna(0)
jugadores['calificacion_media'] = pd.to_numeric(jugadores['calificacion_media'], errors='coerce').fillna(0)
jugadores['tarjetas_amarillas'] = pd.to_numeric(jugadores['tarjetas_amarillas'], errors='coerce').fillna(0)
jugadores['tarjetas_rojas'] = pd.to_numeric(jugadores['tarjetas_rojas'], errors='coerce').fillna(0)

#Scatterplot de Valor de Mercado vs. Calificación Media para jugadores con >=180 minutos jugados
st.header("4. Valor de Mercado vs. Rendimiento de Jugadores Clave (>=180 minutos jugados)")

#Filtro Jugaodores que han jugado al menos 180 minutos
df_180 = jugadores[jugadores['minutos_jugados'] >= 180].copy()

col_fil1, col_fil2, col_fil3 = st.columns(3)
with col_fil1:
    opcion_equipo = ["Todos"] + sorted(df_180['seleccion_nacional'].dropna().unique())
    select_equipo = st.selectbox("Filtrar por Equipo Nacional", opcion_equipo, key="scatter_equipo")
with col_fil2:
    posicion_opcion = ["Todos"] + sorted(df_180['posicion'].dropna().unique())
    select_posicion = st.selectbox("Filtrar por Posición", posicion_opcion,key="scatter_posicion")
with col_fil3:
    min_partidos, max_partidos = int(df_180['partidos_jugados'].min()), int(df_180['partidos_jugados'].max())
    select_partidos = st.slider("Filtrar por Partidos Jugados", min_partidos, max_partidos, (min_partidos, max_partidos))

df_scatter = df_180.copy()
if select_equipo != "Todos":
    df_scatter = df_scatter[df_scatter['seleccion_nacional'] == select_equipo]
if select_posicion != "Todos":
    df_scatter = df_scatter[df_scatter['posicion'] == select_posicion]
df_scatter = df_scatter[(df_scatter['partidos_jugados'] >= select_partidos[0]) & (df_scatter['partidos_jugados'] <= select_partidos[1])]

if not df_scatter.empty:
    corr = df_scatter['valor_mercado'].corr(df_scatter['calificacion_media'])

    fig_scatter = px.scatter(
        df_scatter,
        x = 'valor_mercado',
        y = 'calificacion_media',
        color = 'posicion',
        hover_name = 'nombre_jugador',
        hover_data = ['seleccion_nacional', 'partidos_jugados', 'minutos_jugados'],
        #trendline="ols",
        title=f"Valor de Mercado (€M) vs. Calificación Media (Jugadores Filtrados: {len(df_scatter)})",
        labels = {"valor_mercado": "Valor de Mercado (€M)", "calificacion_media": "Calificación Media"}
    )
    fig_scatter.update_traces(marker=dict(size=12, opacity=0.7, line=dict(width=1, color='DarkSlateGrey')))
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.info(f"Insight Estadístico: La correlación entre el Valor de Mercado y la Calificación Media es **{corr:.3f}**.")
else:
    st.warning("No hay jugadores que cumplan con los criterios de filtrado seleccionados.")
        
#top15 de mejores jugadores según métrica
st.header("5. Top 15 Jugadores según Métrica de Rendimiento")

safe_min = np.where(jugadores['minutos_jugados'] == 0, np.nan, jugadores['minutos_jugados']) #Para no dividir entre cero

jugadores['goles_por_min'] = jugadores['goles'] / safe_min
jugadores['asistencias_por_min'] = jugadores['asistencias'] / safe_min
jugadores['g/a_por_min'] = (jugadores['goles'] + jugadores['asistencias']) / safe_min
jugadores['conceded_por_min'] = jugadores['goles_concedidos'] / safe_min
jugadores['amarillas_por_min'] = jugadores['tarjetas_amarillas'] / safe_min
jugadores['rojas_por_min'] = jugadores['tarjetas_rojas'] / safe_min

#Ratings ponderado: Incluir rendimiento con penalizacion por tarjetas y goles en contra
jugadores['rating_ponderado'] = (
    (jugadores['calificacion_media']*10)+
    (jugadores['g/a_por_min']*900*5) -
    (jugadores['amarillas_por_min']*2) -
    (jugadores['rojas_por_min']*5) -
    (jugadores['conceded_por_min']*3)
)

#Ranking Valor mercado
jugadores['rank_valor_mercado'] = jugadores['valor_mercado'].rank(ascending=False, method='min').astype(int)

#Opciones de métricas para ranking
metricas_opciones = {
    "Score Ponderado": "rating_ponderado",
    "Goles + Asistencias por Minuto": "g/a_por_min",
    "Goles por Minuto": "goles_por_min",
    "Asistencias por Minuto": "asistencias_por_min",
    "Calificación Media": "calificacion_media"
}

label_select = st.selectbox("Seleccionar Métrica para Ranking", list(metricas_opciones.keys()))
col_select = metricas_opciones[label_select]

#Jugadores con al menos 45 minutos jugados
df_ranked = jugadores[jugadores['minutos_jugados'] >= 45].sort_values(by=col_select, ascending=False).head(15).copy()
df_ranked['vm_rank_str'] = df_ranked['rank_valor_mercado'].apply(lambda r: f"VM Rank: #{r}")

fig_top15 = px.bar(
    df_ranked,
    x=col_select,
    y='nombre_jugador',
    orientation='h',
    color='valor_mercado',
    text='vm_rank_str',
    hover_data=['seleccion_nacional', 'posicion', 'valor_mercado', 'rank_valor_mercado'],
    title=f"Top 15 Jugadores por {label_select} (Min. 45 mins)",
    labels={col_select: label_select, 'nombre_jugador': 'Jugador', 'valor_mercado': 'Valor Mercado (€M)'},
    color_continuous_scale="Viridis"
)
fig_top15.update_layout(yaxis=dict(autorange="reversed"))
fig_top15.update_traces(textposition='inside')
st.plotly_chart(fig_top15, use_container_width=True)

#Burbujas Minutos Jugados, Calificación Media y Valor de Mercado
st.header("6. Burbujas: Minutos Jugados, Calificación Media y Valor de Mercado")

col_b1, col_b2 = st.columns(2)
with col_b1:
    bub_equipo = st.selectbox("Seleccione Equipo", ["Todos"] + sorted(list(jugadores['seleccion_nacional'].dropna().unique())), key="bub_equipo")
with col_b2:
    bub_posicion = st.selectbox("Seleccione Posición", ["Todos"] + sorted(list(jugadores['posicion'].dropna().unique())), key="bub_posicion")

df_bubble = jugadores[jugadores['minutos_jugados'] > 0].copy()
if bub_equipo != "Todos":
    df_bubble = df_bubble[df_bubble['seleccion_nacional'] == bub_equipo]
if bub_posicion != "Todos":
    df_bubble = df_bubble[df_bubble['posicion'] == bub_posicion]

#Resaltar goleadores
df_bubble['marco_goles'] = df_bubble['goles'].apply(lambda g: 'Marco gol(es)' if g > 0 else 'No Goles')

fig_bubble = px.scatter(
    df_bubble,
    x='minutos_jugados',
    y='calificacion_media',
    size='valor_mercado',
    color='marco_goles',
    color_discrete_map={'Marco gol(es)': '#2ECC71', 'No Goles': '#E74C3C'},
    hover_name='nombre_jugador',
    hover_data=['seleccion_nacional', 'posicion', 'valor_mercado', 'goles', 'asistencias'],
    title="Minutos Jugados vs. Calificacion Media (Tamaño Burbuja = Valor Mercado, Color = Marcador de Goles)",
    labels={
        'minutos_jugados': 'Minutos Jugados',
        'calificacion_media': 'Calificacion Media',
        'marco_goles': 'Estado de Gol'
    },
    size_max=40
)

#Linea de referencia para calificación media promedio (6.5)
avg_line = 6.5
fig_bubble.add_hline(y=avg_line, line_dash="dash", line_color="gray", annotation_text="Calificacion Benchmark (6.5)")

st.plotly_chart(fig_bubble, use_container_width=True)

st.header("WC 2026 - Bloque 2 - Analísis de Impacto Arbitral")

#Contar tarjetas
tarjetas_pp = (
    eventos[eventos['tipo_evento'].isin(['Yellow Card', 'Red Card'])]
    .groupby('index_partido')
    .size()
    .reset_index(name='conteo_tarjeta')
)

partido_tarjeta = partidos.merge(tarjetas_pp, on='index_partido', how='left')
partido_tarjeta['conteo_tarjeta'] = partido_tarjeta['conteo_tarjeta'].fillna(0)

#Boxplot Distribución de Tarjetas por partido, agrupado por ronda del Mundial 

st.header("7. Distribución de Tarjetas por Partido y Ronda del Mundial")

fig_box = px.box(
    partido_tarjeta,
    x='ronda',
    y='conteo_tarjeta',
    points="all",
    hover_data=['index_partido', 'seleccion_local', 'seleccion_visitante', 'arbitro_partido'],
    title="Distribución de Tarjetas por Partido según Ronda del Mundial",
    labels={'ronda': 'Etapa del Mundial', 'conteo_tarjeta': 'Tarjetas Totales (Amarillas + Rojas)'},
    color='ronda'
)

fig_box.update_traces(marker=dict(size=8, opacity=0.7))
fig_box.update_layout(showlegend=False, height=500)
st.plotly_chart(fig_box, use_container_width=True)

st.markdown("""
**Insight Analítico:**
* ¿Aumenta la densidad de tarjetas durante las fases de eliminación directa debido a una mayor presión, o bien los árbitros permiten que el juego fluya más a medida que los equipos avanzan?
* **Partidos atípicos:** Los puntos que aparecen muy por encima de los diagramas de caja señalan encuentros específicos de alta tensión (por ejemplo, momentos intensas o partidos con un elevado número de faltas).
""")

#Indice de Intervención Arbitral: Ponderación de eventos por partido

st.header("8. Índice de Invervención Arbitral")

#Ponderacion de intervencion de arbitro segun evento
evento_weights = {
    'Yellow Card': 1.0,
    'Red Card': 3.0,
    'VAR Review': 1.0,
    'Goal': 0.2
}

eventos['evento_weights'] = eventos['tipo_evento'].map(evento_weights).fillna(0)

intervencion_partido = (
    eventos.groupby('index_partido')['evento_weights']
    .sum()
    .reset_index(name='index_intervencion')
)

partidos_ref = partidos.merge(intervencion_partido, on='index_partido', how='left')
partidos_ref['index_intervencion'] = partidos_ref['index_intervencion'].fillna(0)

col_ref1, col_ref2 = st.columns(2)

with col_ref1:
    opcion_ronda = ["Todos"] + sorted(list(partidos_ref['ronda'].dropna().unique()))
    select_ronda = st.selectbox("Filtrar por Ronda", opcion_ronda, key="ref_ronda")

with col_ref2:
    all_equipo_ref = sorted(list(set(partidos_ref['seleccion_local'].unique()).union(set(partidos_ref['seleccion_visitante'].unique()))))
    equipo_opcion_ref = ["Todos"] + all_equipo_ref
    select_equipo_ref = st.selectbox("Filtrar por Equipo", equipo_opcion_ref, key="ref_equipo")

#Aplicar los filtros
df_ref_filtro =  partidos_ref.copy()
if select_ronda != "Todos":
    df_ref_filtro = df_ref_filtro[df_ref_filtro['ronda'] == select_ronda]
if select_equipo_ref != "Todos":
    df_ref_filtro = df_ref_filtro[(df_ref_filtro['seleccion_local'] == select_equipo_ref) | (df_ref_filtro['seleccion_visitante'] == select_equipo_ref)]

if not df_ref_filtro.empty:

    ref_means = df_ref_filtro.groupby('arbitro_partido')['index_intervencion'].mean().reset_index(name='index_mean')
    ref_means = ref_means.sort_values(by='index_mean', ascending=True)
    ref_orden = ref_means['arbitro_partido'].tolist()

    fig_ref = go.Figure()

    fig_ref.add_trace(
        go.Scatter(
            x=df_ref_filtro['index_intervencion'],
            y=df_ref_filtro['arbitro_partido'],
            mode='markers',
            name='Partido Individual',
            marker=dict(size=9, color='#64B5F6', opacity=0.8, line=dict(width=1, color='DarkSlateGrey')),
        text=df_ref_filtro.apply(lambda r: f"Partido: {r['seleccion_local']} vs {r['seleccion_visitante']}<br>Ronda: {r['ronda']}", axis=1),
        hoverinfo='text+x+y'
        )
    )
    fig_ref.add_trace(
        go.Scatter(
            x=ref_means['index_mean'],
            y=ref_means['arbitro_partido'],
            mode='markers',
            name='Promedio Arbitro',
            marker=dict(
                symbol='diamond',
                size=14,
                color='#FFD700',
                line=dict(width=1.5, color='#FFFFFF')
            ),
            hoverinfo='x+y'
        )
    )

    fig_ref.update_layout(
        title="Índice de Intervención Arbitral por Partido (Diamante = Promedio)",
        xaxis=dict(
            title="Índice de Intervención Arbitral",
            showgrid=True,
            gridcolor='rgba(255, 255, 255, 0.1)',
            zeroline=True,
            zerolinecolor='rgba(255, 255, 255, 0.2)'
        ),
        yaxis=dict(
            title="Árbitro",
            categoryorder='array',
            categoryarray=ref_orden,
            showgrid=True,
            gridcolor='rgba(255, 255, 255, 0.1)'
        ),
        height=max(450, len(ref_orden) * 32),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=150, r=40, t=80, b=50)
    )

    st.plotly_chart(fig_ref, use_container_width=True)
else:
    st.warning("No se encontraron resultados para los filtros de etapa y equipo seleccionados.")
