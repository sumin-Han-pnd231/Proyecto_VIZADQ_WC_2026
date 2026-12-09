import sys
import subprocess

#Librerias que se van a usar
REQUIRED_LIBRARIES = ['pandas', 'numpy', 'matplotlib', 'seaborn', 'scikit-learn', 'tabulate', 'plotly', 'openpyxl']

print("=== Revisando Paquetes ===")
for library in REQUIRED_LIBRARIES:
    import_name = 'sklearn' if library == 'scikit-learn' else library
    
    try:
        __import__(import_name)
    except ImportError:
        print(f"📦 Library '{library}' no encontrado. Instalando...")
        # Runs 'pip install <library>' silently in the background
        subprocess.check_call([sys.executable, "-m", "pip", "install", library])
        print(f"✅ '{library}' instalado exitosamente!")

print("Todos los paquetes verificados\n")

import pandas as pd
import numpy as np
import matplotlib as plt
import matplotlib.pyplot as plt
import seaborn as sns
import re

pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)
pd.set_option("display.width", 1000)


### EXTRACCIÓN DATOS PARTIDOS


df_registroPartidos = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/2026match_register.csv", sep = ';')
df_registroJugadores = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/2026squads_and_players.csv", sep = ';')
df_alineaciones = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/2026match_lineups.csv", sep = ';')
df_estadisticasJugadores = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/2026player_stats.csv", sep = ';')
df_arbitros = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/index_referees.csv", sep = ';')
df_estadios = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/worldcup_venues.csv", sep = ';')
df_etapas = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/tournament_stages.csv", sep = ',')
df_matches = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/matches_mundial2026.csv", sep = ';')
df_selecciones = pd.read_csv("https://raw.githubusercontent.com/sumin-Han-pnd231/Datasets_WC_AdqVis/refs/heads/main/2026nationalteams.csv", sep = ',')


## Exploración inicial de los Datasets:


#### Tamaño de Datasets:


print(f"Tamaño del dataset df_registrosPartidos: {(df_registroPartidos.shape)}")
print(f"Tamaño del dataset df_registroJugadores: {(df_registroJugadores.shape)}")
print(f"Tamaño del dataset df_alineaciones: {(df_alineaciones.shape)}")
print(f"Tamaño del dataset df_estadisticasJugadores: {(df_estadisticasJugadores.shape)}")
print(f"Tamaño del dataset df_arbitros: {(df_arbitros.shape)}")
print(f"Tamaño del dataset df_estadios: {(df_estadios.shape)}")
print(f"Tamaño del dataset df_etapas: {(df_etapas.shape)}")
print(f"Tamaño del dataset df_matches: {(df_matches.shape)}")
print(f"Tamaño del dataset df_selecciones: {(df_selecciones.shape)}")


#### Formato de Datos de cada Datasets:


print(df_registroPartidos.dtypes)
print("\n")
print(df_registroJugadores.dtypes)
print("\n")
print(df_alineaciones.dtypes)
print("\n")
print(df_estadisticasJugadores.dtypes)
print("\n")
print(df_arbitros.dtypes)
print("\n")
print(df_estadios.dtypes)
print("\n")
print(df_etapas.dtypes)
print("\n")
print(df_matches.dtypes)
print("\n")
print(df_selecciones.dtypes)


#### Vistazo de los Datasets

print("•Registro Partidos:")
print(df_registroPartidos.sample(5))
print("•Registro Jugadores:")
print(df_registroJugadores.sample(5))
print("•Selecciones:")
print(df_selecciones.sample(5))
print("•Alineaciones")
print(df_alineaciones.sample(5))
print("•Estadisticas Jugadores:")
print(df_estadisticasJugadores.sample(5))
print("•Arbitros:")
print(df_arbitros.sample(5))
print("•Estadios:")
print(df_estadios.sample(5))
print("•Etapas:")
print(df_etapas.sample(5))
print("•Partidos:")
print(df_matches.sample(5))


#### Visualización Exploratorio (df_registroPartidos)


#Las columnas id se saltaran
plt.figure(figsize=(10,5))
sns.countplot(data=df_registroPartidos, y='event_type', order=df_registroPartidos['event_type'].value_counts().index, palette='viridis')
plt.title('Frecuencia de Eventos de los Partidos')
plt.show()

plt.figure(figsize=(10, 4))
sns.histplot(data=df_registroPartidos, x='minute', kde=True, bins=30, color='teal')
plt.title('Distribución de todos los eventos a lo largo de los minutos del partido')
plt.xlabel('Minuto')
plt.show()

plt.figure(figsize=(12, 6))
sns.boxplot(data=df_registroPartidos, x='minute', y='event_type')
plt.title('Distribución de tiempos según el tipo de evento')
plt.show()


#### Visualización Exploratorio (df_registroJugadores)

#Distribución de valor de mercado
plt.figure(figsize=(10, 4))
sns.histplot(data=df_registroJugadores, x='market_value_eur', kde=True, log_scale=False, color='Green', bins = 25)
plt.title('Distribución de los valores de mercado de los jugadores (EUR)')
plt.xlabel('Valor de mercado(en Millones)')
plt.show()

#Distribución de Posiciones:
plt.figure(figsize=(10,5))
sns.countplot(data=df_registroJugadores, y='position', order=df_registroJugadores['position'].value_counts().index, palette='viridis')
plt.title('Frecuencia de Posiciones')
plt.show()

#Experiencia vs Productividad
import plotly.express as px

#Drop NA para que no se crashee
df_clean = df_registroJugadores.dropna(subset=['market_value_eur']).copy()

fig = px.scatter(
    df_clean, 
    x="caps", 
    y="international_goals", 
    color="position", 
    size="market_value_eur",
    hover_name="player_name",
    hover_data=["club_team", "market_value_eur"], 
    size_max=40,
    opacity=0.6,
    title="Experiencia vs Productividad (Explorador Interactiva)",
    labels={"caps": "Caps Internacional", "international_goals": "Goles Internacional"}
)

fig.update_layout(xaxis_showgrid=True, yaxis_showgrid=True)
fig.show()

#Valor mercado por posicion
plt.figure(figsize=(10, 5))
sns.boxplot(data=df_registroJugadores, x='position', y='market_value_eur', palette='Set2')
#plt.yscale('log') # Useful if the valuation gap is massive
plt.title('Valor mercado através de posiciones')
plt.ylabel('Valor Mercado (millones de EUR)')
plt.show()

#### Visualización Exploratorio (df_estadisticasJugadores)

plt.figure(figsize=(10, 6))
sns.scatterplot(
    data=df_estadisticasJugadores, 
    x='assists', 
    y='goals', 
    hue='position', 
    alpha=0.8, 
    s=100
)
plt.title('Standalone Player Production Matrix: Goals vs. Assists')
plt.xlabel('Assists Recorded')
plt.ylabel('Goals Scored')
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()

#Distribucion de rendimiento
plt.figure(figsize=(9, 4))
sns.histplot(data=df_estadisticasJugadores, x='average_rating', kde=True, color='blue', bins=20)
plt.title('Distribución de las valoraciones medias del torneo')
plt.xlabel('Rendimiento de partido promedio')
plt.ylabel('Conteo de Jugadores')
plt.show()

#Disciplinario
plt.figure(figsize=(10, 5))
sns.boxplot(data=df_estadisticasJugadores, x='position', y='yellow_cards', palette='YlOrRd')
plt.title('Perfil de exposición a tarjetas amarillas por posición')
plt.xlabel('Posición')
plt.ylabel('Tarjetas amarillas acumuladas')
plt.show()

#### Identificación de registros Duplicados

datasets = {
    "df_registpart": df_registroPartidos,                  
    "df_jugadores": df_registroJugadores,        
    "df_alineaciones": df_alineaciones, 
    "df_estadisticas": df_estadisticasJugadores, 
    "df_arbitros": df_arbitros,
    "df_estadios": df_estadios,
    "df_etapas": df_etapas,
    "df_matches": df_matches,
    "df_selecciones": df_selecciones        
}

primary_keys = {
    "df_registpart": "event_id",
    "df_jugadores": "player_id",
    "df_alineaciones": "lineup_id",
    "df_estadisticas": "player_id",
    "df_arbitros": "referee_id",
    "df_estadios": "venue_id",
    "df_etapas": "stage_id",
    "df_matches": "match_id",
    "df_selecciones": "team_id"
}

summary_data = []

for name, df_obj in datasets.items():
    total_rows = len(df_obj)
    duplicate_rows = df_obj.duplicated().sum()
    
    pk = primary_keys.get(name)
    if pk in df_obj.columns:
        duplicate_pks = df_obj.duplicated(subset=[pk]).sum()
    else:
        duplicate_pks = "N/A"
        
    summary_data.append({
        "Nombre Dataset": name,
        "Registros totales": total_rows,
        "Registros Duplicados": duplicate_rows,
        "Primary Keys Duplicados": duplicate_pks
    })

summary_data
#### Identificación de Nulos

print("Porcentaje de Nulos df_registrosPartidos: ")
print(round(df_registroPartidos.isnull().sum()/len(df_registroPartidos)*100,2))
print("Porcentaje de Nulos df_registroJugadores:")
print(round(df_registroJugadores.isnull().sum()/len(df_registroJugadores)*100,2))
print("Porcentaje de Nulos df_selecciones:")
print(round(df_selecciones.isnull().sum()/len(df_selecciones)*100),2)
print("Porcentaje de Nulos df_alineaciones:")
print(round(df_alineaciones.isnull().sum()/len(df_alineaciones)*100),2)
print("Porcentaje de Nulos df_estadisticasJugadores:")
print(round(df_estadisticasJugadores.isnull().sum()/len(df_estadisticasJugadores)*100),2)
print("Porcentaje de Nulos df_arbitros:")
print(round(df_arbitros.isnull().sum()/len(df_arbitros)*100),2)
print("Porcentaje de Nulos df_estadios:")
print(round(df_estadios.isnull().sum()/len(df_estadios)*100),2)
print("Porcentaje de Nulos df_etapas:")
print(round(df_etapas.isnull().sum()/len(df_etapas)*100),2)
print("Porcentaje de Nulos df_matches:")
print(round(df_matches.isnull().sum()/len(df_matches)*100),2)


dfRegistroEventos = df_registroPartidos.merge(
    df_registroJugadores[['player_id', 'player_name']],
    on ='player_id',
    how ='left'
)

dfRegistroEventos.drop(columns=['player_id'], inplace=True)
dfRegistroEventos = dfRegistroEventos.rename(columns={'event_id': 'index_evento', 'match_id': 'index_partido', 'minute': 'minuto_evento', 'event_type': 'tipo_evento',
                                                      'team_id': 'seleccion_evento', 'player_name': 'nombre_jugador'})
dfRegistroEventos.set_index('index_evento', inplace = True)

dfRegistroEventos.head()

dfRegistroEventos.dtypes

equipos = (
    df_selecciones.dropna(subset = ['team_id'])
    .drop_duplicates(subset = 'team_id')
    [['team_id', 'team_name']]
    .copy()
    .rename(columns={'team_id': 'home_team_id', 'team_name': 'seleccion_local'})
)
#Borramos donde no exista un team_id, revisando el excel hay equipos que no participan en el mundial y solo sonruido. También quitamos posibles
#duplicados en caso de que puedan dañar el merge posterior. Después cambiamos el nombre de las columnas para poder estandarizar los nombres entre bases de datos. 

equipos_visitantes = equipos.rename(
    columns = {'home_team_id': 'away_team_id', 'seleccion_local': 'seleccion_visitante'}
)

fases = df_etapas.drop_duplicates(subset = 'stage_id')
estadios = df_estadios.drop_duplicates(subset = 'venue_id')
arbitros = df_arbitros.drop_duplicates(subset = 'referee_id')
#Misma lógica que en el anterior bloque, borramos duplicados para que no haya problemas con el merge. Ya que, en la base de datos de stage hay dos duplicados
#y más problemas que se corregirán en los bloques posteriores. 

partidos = (
    df_matches
    .merge(equipos, on = 'home_team_id', how = 'left', validate = 'many_to_one')
    .merge(equipos_visitantes, on = 'away_team_id', how = 'left', validate = 'many_to_one')
    .merge(fases[['stage_id', 'stage_name']], on = 'stage_id', how = 'left', validate = 'many_to_one')
    .merge(estadios[['venue_id', 'stadium_name', 'city', 'country']], on = 'venue_id', how = 'left', validate = 'many_to_one')
    .merge(arbitros[['referee_id', 'name']], on = 'referee_id', how = 'left', validate = 'many_to_one')
)
#Hacemos un merge entre todas las bases de datos necesarias para crear el nuevo dataframe de partidos,
#validamos que cada clave de partido encuentre como máximo una fila en cada tabla auxiliar, para evitar duplicar partidos.

df_matches = df_matches.drop_duplicates()
ronda = partidos['stage_name'].str.strip()

prorroga = (
    partidos['result_type'].astype('string').str.contains('extra time|penalt', case = False, na = False)
    | partidos['home_penalty_score'].notna()
    | partidos['away_penalty_score'].notna()
)

Partidos = partidos.assign(
    index_partido = partidos['match_id'],
    ronda = ronda,
    prorroga = np.where(prorroga, 'SI', 'NO'),
    penalty_local = partidos['home_penalty_score'].fillna(0),
    penalty_visitante = partidos['away_penalty_score'].fillna(0),
    arbitro_partido = partidos['name'],
    seleccion_local = partidos['seleccion_local'],
    seleccion_visitante = partidos['seleccion_visitante'],
    estadio = partidos['stadium_name'],
    ciudad_partido = partidos['city'],
    pais_partido = partidos['country'],
    fecha_partido = partidos['date'],
    marcador_local = partidos['home_score'],
    marcador_visitante = partidos['away_score'],
 )[[
    'index_partido', 'fecha_partido', 'ronda', 'estadio', 'ciudad_partido', 'pais_partido',
    'seleccion_local', 'seleccion_visitante', 'marcador_local',
    'marcador_visitante', 'prorroga', 'penalty_local',
    'penalty_visitante', 'arbitro_partido'
 ]].copy()

Partidos.set_index('index_partido', inplace = True)

def normalizar_fecha(fecha):
    fecha = str(fecha).strip().lower()

    # 1. Formato ISO: 2026-06-13T19:00:00Z
    patron = r'^(\d{4})-(\d{2})-(\d{2})'
    m = re.match(patron, fecha)
    if m:
        return f'{m.group(1)}-{m.group(2)}-{m.group(3)}'

    # 2. Formato compacto: 20260614
    patron = r'^(\d{4})(\d{2})(\d{2})$'
    m = re.match(patron, fecha)
    if m:
        return f'{m.group(1)}-{m.group(2)}-{m.group(3)}'

    # 3. Formatos numéricos: 14/06/2026, 06/12/2026
    patron = r'^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$'
    m = re.match(patron, fecha)
    if m:
        a, b, ano = map(int, m.groups())
        
        # MEDIDA DE SEGURIDAD PARA LA LÓGICA:
        # Si el primer número es 6 o 7 (junio/julio), pero el segundo número es un día válido (1-31),
        # significa que se escribió en formato MM/DD/AAAA. Los intercambiamos para garantizar el formato DD/MM/AAAA.
        if a in (6, 7) and b <= 31:
            dia, mes = b, a
        elif a > 12:  # Formato tradicional DD/MM/AAAA donde el día es mayor que 12
            dia, mes = a, b
        else:
            dia, mes = a, b

        return f'{ano:04d}-{mes:02d}-{dia:02d}'

    # 4. Fechas con nombres de meses en español e inglés
    meses = {
        'junio': 'jun',
        'julio': 'jul', 
        'june': 'jun', 'july': 'jul'
    }

    for es, en in meses.items():
        fecha = re.sub(rf'\b{es}\b', en, fecha)

    fecha = re.sub(r'\bde\b', '', fecha)
    fecha = re.sub(r'\s+', ' ', fecha).strip()
    
    # Combined list handling short and full names
    formatos = [
        '%d %b %Y',   # 12 jun 2026
        '%d %B %Y',   # 12 June 2026
        '%B %d, %Y',  # June 13, 2026
        '%b %d, %Y',  # Jun 13, 2026
        '%b %d %Y',
        '%d-%b-%Y',
        '%d-%b-%y',
        '%d %b %y'
    ]

    for formato in formatos:
        try:
            return pd.to_datetime(
                fecha, format = formato, errors='raise'
            ).strftime('%Y-%m-%d')
        except ValueError:
            continue

    return None


# Aplicar la función a la columna
Partidos['fecha_partido'] = (
    Partidos['fecha_partido']
    .apply(normalizar_fecha)
)

# Convertir a fecha y mostrar en formato dd/mm/aa
Partidos['fecha_partido'] = pd.to_datetime(
    Partidos['fecha_partido'], errors='coerce'
).dt.strftime('%d/%m/%y')

#Partidos['fecha_partido'] = Partidos['fecha_partido'].dt.strftime('%d/%m/%y')
Partidos.head(10)


Partidos

Partidos.dtypes


#Tabla de búsqueda de equipos para asociar el team_id con el nombre de la 
#seleccion_nacional
teams_lookup = (
    df_selecciones.dropna(subset=['team_id'])
    .drop_duplicates(subset='team_id')[['team_id', 'team_name']]
    .rename(columns={'team_name': 'seleccion_nacional'})
)

#Merge el registro de jugadores con la información del equipo para obtener datos 
#de selección y del club
jugadores_base = df_registroJugadores.merge(teams_lookup, on='team_id', how='left')

#Merge con estadisticas del torneo
#Nota: Ambos dataframes contienen 'player_name'; utilizaremos los nombres de registro limpios.
jugadores_merged = jugadores_base.merge(
    df_estadisticasJugadores.drop(columns=['player_name', 'team_id', 'position'], errors='ignore'),
    on='player_id',
    how='left'
)

#Llenar valores NAN con 0s
metricas_zero = [
    'matches_played', 'minutes_played', 'goals', 'assists', 'shots',
    'yellow_cards', 'red_cards', 'saves', 'goals_conceded'
]
for col in metricas_zero:
    if col in jugadores_merged.columns:
        jugadores_merged[col] = jugadores_merged[col].fillna(0)

jugadores = pd.DataFrame({
    'nombre_jugador': jugadores_merged['player_name'],
    'seleccion_nacional': jugadores_merged['seleccion_nacional'],
    'club_jugador': jugadores_merged['club_team'],
    'partidos_seleccion': jugadores_merged['caps'],
    'posicion': jugadores_merged['position'],
    'valor_mercado': jugadores_merged['market_value_eur'],
    'partidos_jugados': jugadores_merged['matches_played'].astype(int),
    'minutos_jugados': jugadores_merged['minutes_played'].astype(int),
    'goles': jugadores_merged['goals'].astype(int),
    'asistencias': jugadores_merged['assists'].astype(int),
    'tiros': jugadores_merged['shots'].astype(int),
    'tarjetas_amarillas': jugadores_merged['yellow_cards'].astype(int),
    'tarjetas_rojas': jugadores_merged['red_cards'].astype(int),
    'paradas': jugadores_merged['saves'].astype(int),
    'goles_concedidos': jugadores_merged['goals_conceded'].astype(int),
    'calificacion_media': jugadores_merged['average_rating']
})

jugadores.set_index('nombre_jugador', inplace=True)
jugadores.sample(10)

jugadores.dtypes

# #### Porcentaje de Nulos en nuevos datasets

print("Porcentaje de Nulos dfRegistroEventos: ")
print(round(dfRegistroEventos.isnull().sum()/len(dfRegistroEventos)*100,2))
print("Porcentaje de Nulos Partidos:")
print(round(Partidos.isnull().sum()/len(Partidos)*100,2))
print("Porcentaje de Nulos jugadores:")
print(round(jugadores.isnull().sum()/len(jugadores)*100),2)

# #### Revisar Registros Duplciados en nuevos datasets

df_eventos_check = dfRegistroEventos.copy()
df_eventos_check=df_eventos_check.reset_index()
df_partidos_check = Partidos.copy()
df_partidos_check = df_partidos_check.reset_index()
df_jugadores_check = jugadores.copy()
df_jugadores_check = jugadores.reset_index()

new_datasets = {
    "eventos": df_eventos_check,
    "partidos": df_partidos_check,
    "jugadores": df_jugadores_check
}

primary_keys2 = {
    "eventos": "index_evento",   
    "partidos": "index_partido",  
    "jugadores": "nombre_jugador" 
}

summary_results = []

for name, df_obj in new_datasets.items():
    total_rows = len(df_obj)
    
    # Comprobación de duplicados exactos (todas y cada una de las columnas coinciden perfectamente)
    exact_duplicates = df_obj.duplicated().sum()
    
    #Revisar los PKs
    pk_col = primary_keys2[name]
    if pk_col in df_obj.columns:
        pk_duplicates = df_obj.duplicated(subset=[pk_col]).sum()
    else:
        pk_duplicates = "Columna Faltante"
        
    summary_results.append({
        "Nombre Dataset": name,
        "Registros Totales": total_rows,
        "Registros Duplciados Exactas": exact_duplicates,
        "Verificación de claves duplicadasd": f"{pk_col} ({pk_duplicates})"
    })

df_summary = pd.DataFrame(summary_results)
print(df_summary.to_markdown(index=False))

# #### -Eventos tiene 9 filas que representan, bien distintos acontecimientos históricos que comparten accidentalmente un identificador, o bien asignaciones de marcador de posición fantasma.
# #### -Partidos tiene 6 filas duplicados que son exactas con los duplicados de los indices. Se pueden eliminar los duplicados sin problema
# #### -Jugadores tiene 0 filas identicas. Sin embargo, los nombres de 7 jugadores aparecen más de una vez. Esto significa que hay diferentes jugadores que comparten el mismo nombre, o bien un jugador que aparece repartido en varias filas.

#Revisar Integridad de IDs
dfRegistroEventos=dfRegistroEventos.reset_index()
Partidos=Partidos.reset_index()
jugadores = jugadores.reset_index()
id_checks = {
    "eventos": {"df": dfRegistroEventos, "id_col": "index_evento"},
    "partidos": {"df": Partidos, "id_col": "index_partido"},
    "jugadores": {"df": jugadores, "id_col": "nombre_jugador"} 
}

print("=== Informe de anomalías en la integridad de los datos ===\n")

for name, info in id_checks.items():
    df_temp = info["df"]
    id_col = info["id_col"]
    
    #Contar ID negativos (solo se aplica si el ID es una columna numérica)
    if pd.api.types.is_numeric_dtype(df_temp[id_col]):
        neg_count = (df_temp[id_col] < 0).sum()
        neg_samples = df_temp[df_temp[id_col] < 0][id_col].head(5).tolist()
    else:
        neg_count = 0  # Las cadenas de nombres en 'jugadores' no pueden ser matemáticamente negativas.
        neg_samples = []

    #Contar "filas fantasma" (solo la columna ID contiene datos; todas las demás columnas son NaN)
    other_cols = [c for c in df_temp.columns if c != id_col]
    #Comprobar si todos los demás atributos son nulos para una fila determinada
    empty_rows = df_temp[df_temp[other_cols].isna().all(axis=1)]
    empty_count = len(empty_rows)
    
    print(f"Dataset: [{name.upper()}]")
    print(f" └── IDs negativos encontrados: {neg_count} {f'(Muestras: {neg_samples})' if neg_count > 0 else ''}")
    print(f" └── Filas fantasma (solo ID, sin otros datos): {empty_count}")
    
    if empty_count > 0:
        print(f"     └── IDs de muestra de filas fantasma: {empty_rows[id_col].head(5).tolist()}")
    print("-" * 50)

# ##### LIMPIEZA DE REGISTROS DUPLICADOS

print("=== LIMPIEZA DE REGISTROS DUPLICADOS ===\n")

#PASO 1: ELIMINAR DUPLICADOS EXACTOS
dfRegistroEventos = dfRegistroEventos.drop_duplicates()
Partidos = Partidos.drop_duplicates()
jugadores = jugadores.drop_duplicates().set_index('nombre_jugador')

print("Se han eliminado con éxito las filas duplicadas totalmente idénticas")

dfRegistroEventos = dfRegistroEventos[dfRegistroEventos['index_evento'] >= 0]
Partidos = Partidos[Partidos['index_partido'] >= 0]
print("IDs negativos eliminados de los conjuntos de datos")

print("\n=== DIAGNÓSTICO DE FILAS FANTASMA POSTERIOR A LA LIMPIEZA ===")

#Eventos
cols_ev = [c for c in dfRegistroEventos.columns if c != 'index_evento']
ghost_ev = dfRegistroEventos[dfRegistroEventos[cols_ev].isna().all(axis=1)]
print(f"- Registros fantasma sin resolver que permanecen en 'dfRegistroEventos': {len(ghost_ev)}")

#Partidos
cols_pt = [c for c in Partidos.columns if c != 'index_partido']
ghost_pt = Partidos[Partidos[cols_pt].isna().all(axis=1)]
print(f"- Registros fantasma sin resolver que permanecen en 'partidos': {len(ghost_pt)}")

#Jugadores
cols_jg = [c for c in jugadores.columns] # All columns, since name is isolated in the index
ghost_jg = jugadores[jugadores[cols_jg].isna().all(axis=1)]
print(f"- Registros fantasma sin resolver que permanecen en 'jugadores': {len(ghost_jg)}")

if len(ghost_ev) > 0: dfRegistroEventos = dfRegistroEventos.drop(ghost_ev.index)
if len(ghost_pt) > 0: Partidos = Partidos.drop(ghost_pt.index)
if len(ghost_jg) > 0: jugadores = jugadores.drop(ghost_jg.index)
print("\n Filas de marcador de posición fantasma o vacías eliminadas por completo.")

jugadores = jugadores.reset_index()

print("=== REPORTE DE CONTROL DE CALIDAD FINAL ===\n")

# Preparar copias limpias para la validación sin alterar tus variables
dfRegistroEventos = dfRegistroEventos.copy()
Partidos = Partidos.copy()
jugadores = jugadores.copy()

final_checks = {
    "eventos": {"df": dfRegistroEventos, "pk": "index_evento"},
    "partidos": {"df": Partidos, "pk": "index_partido"},
    "jugadores": {"df": jugadores, "pk": "nombre_jugador"}
}

for name, info in final_checks.items():
    df_obj = info["df"]
    pk = info["pk"]
    
    # 1. Duplicados Exactos
    exact_dup = df_obj.duplicated().sum()
    
    # 2. Claves Primarias Duplicadas
    pk_dup = df_obj.duplicated(subset=[pk]).sum()
    
    # 3. Validar si quedan IDs Negativos (solo numéricos)
    if pd.api.types.is_numeric_dtype(df_obj[pk]):
        neg_ids = (df_obj[pk] < 0).sum()
    else:
        neg_ids = 0
        
    # 4. Validar filas completamente vacías (Ghost Rows)
    other_cols = [c for c in df_obj.columns if c != pk]
    ghosts_left = df_obj[df_obj[other_cols].isna().all(axis=1)].shape[0]
    
    print(f"Dataset: [{name.upper()}]")
    print(f" ├── ¿Duplicados exactos de filas?: {'Error (' + str(exact_dup) + ')' if exact_dup > 0 else '0'}")
    print(f" ├── ¿Claves primarias duplicadas ({pk})?: {'DetectadoO (' + str(pk_dup) + ')' if pk_dup > 0 else '0 (100% Únicas)'}")
    print(f" ├── ¿Se encontraron IDs negativos?: {'Error (' + str(neg_ids) + ')' if neg_ids > 0 else '0'}")
    print(f" └── ¿Quedan filas fantasma/vacías?: {'Error (' + str(ghosts_left) + ')' if ghosts_left > 0 else '0'}")
    print("-" * 55)


#Eliminar todo index_evento duplicados
dfRegistroEventos = dfRegistroEventos.reset_index(drop=True)
dfRegistroEventos['index_evento'] = range(1, len(dfRegistroEventos) + 1)

#Verificacion Final
final_dup_cont = dfRegistroEventos.duplicated(subset=['index_evento']).sum()
print(f"Duplicados restantes de index_evento: {final_dup_cont}")


#Extrae los nombres que aparecen más de una vez
repeated_names = jugadores[jugadores.duplicated(subset=['nombre_jugador'])]['nombre_jugador'].unique()
print(f"Los nombres repetidos son: {list(repeated_names)}\n")

#Inspectar
clashing_profiles = jugadores[jugadores['nombre_jugador'].isin(repeated_names)].sort_values(by='nombre_jugador')
print(clashing_profiles[['nombre_jugador', 'seleccion_nacional', 'posicion', 'partidos_jugados', 'valor_mercado']].to_markdown(index=False))


# 1. Delantero de Canada = Ali Ahmed
# 2. Portero Saudi Arabia = Nombre real: Ahmed Al-Kassar
# Let's replace the Saudi GK row name:
saudi_gk_mask = (jugadores['nombre_jugador'] == 'Ali Ahmed') & (jugadores['seleccion_nacional'] == 'Saudi Arabia')
jugadores.loc[saudi_gk_mask, 'nombre_jugador'] = 'Ahmed Al-Kassar' 

#Correción Nombres Mc
#Para distinguir entre los cuatro jugadores de Escocia, filtramos por sus valores de mercado específicos o sus posiciones:

#1: Defensa Escocia (Scott MCKENNA. Equipo Dinamo Zagreb)
jugadores.loc[(jugadores['nombre_jugador'] == 'Mc') & (jugadores['seleccion_nacional'] == 'Scotland') & (jugadores['posicion'] == 'DEF'), 'nombre_jugador'] = 'Scott McKenna'

#2: Mediocampo Escocia valor 7.00 (Scott McTominay. Equipo Napoli)
jugadores.loc[(jugadores['nombre_jugador'] == 'Mc') & (jugadores['seleccion_nacional'] == 'Scotland') & (jugadores['valor_mercado'] == 7.0046), 'nombre_jugador'] = 'Scott McTominay'

#3: Mediocampo USA valor 12.61 (Weston McKennie)
jugadores.loc[(jugadores['nombre_jugador'] == 'Mc') & (jugadores['seleccion_nacional'] == 'USA') & (jugadores['posicion'] == 'MID'), 'nombre_jugador'] = 'Weston McKennie'

#4: Defensa USA valor 20.37 (Mark McKenzie)
jugadores.loc[(jugadores['nombre_jugador'] == 'Mc') & (jugadores['seleccion_nacional'] == 'USA') & (jugadores['posicion'] == 'DEF'), 'nombre_jugador'] = 'Mark McKenzie'

#5: Mediocampo Escocia valor 6.48 (John McGinn)
jugadores.loc[(jugadores['nombre_jugador'] == 'Mc') & (jugadores['seleccion_nacional'] == 'Scotland') & (jugadores['valor_mercado'] == 6.484), 'nombre_jugador'] = 'John McGinn'

#6: Mediocampo Escocia valor 3.17 (Kenny McLean)
jugadores.loc[(jugadores['nombre_jugador'] == 'Mc') & (jugadores['seleccion_nacional'] == 'Scotland') & (jugadores['valor_mercado'] == 3.1726), 'nombre_jugador'] = 'Kenny McLean'

#7: Mediocampo Nueva Zelandes (Callum McCowatt)
jugadores.loc[(jugadores['nombre_jugador'] == 'Mc') & (jugadores['seleccion_nacional'] == 'New Zealand'), 'nombre_jugador'] = 'Callum McCowatt'


#Extrae los nombres que aparecen más de una vez
repeated_names = jugadores[jugadores.duplicated(subset=['nombre_jugador'])]['nombre_jugador'].unique()
print(f"Los nombres repetidos son: {list(repeated_names)}\n")

#VOLVER A SETEAR LOS INDEX A LOS 3 DFS DESPUES DE MANEJAR DUPLICADOS!!!!!!!
dfRegistroEventos.set_index('index_evento', inplace=True)
Partidos.set_index('index_partido', inplace=True)
jugadores.set_index('nombre_jugador', inplace=True)

# ### Visualización de nuevos Datasets:

# #### Dataframe Eventos:

#Revisar inconsistencias o errores de escritura en tipo de eventos
plt.figure(figsize=(10, 4))
sns.countplot(
    data=dfRegistroEventos.reset_index(drop=True), 
    y='tipo_evento', 
    order=dfRegistroEventos['tipo_evento'].value_counts().index, 
    palette='pastel'
)
plt.title('Revisar si hay nombres errores tipográficos en tipo_evento')
plt.xlabel('Conteo')
plt.ylabel('Categoria Tipo de Evento')
plt.show()

#Revisar anomalas fuera de tiempo
plt.figure(figsize=(10, 3))
sns.boxplot(data=dfRegistroEventos.reset_index(drop=True), x='minuto_evento', color='green')
plt.title('Revisar si hay valores atípicos en los minutos (p. ej., números negativos o valores excesivamente altos).')
plt.xlabel('Minuto de Evento')
plt.show()

#Inputación por Interpolación
#Los minutos no pueden ser negativos, y cualquier valor superior a 130 significa un error de entrada de datos.
minutos_inval = (dfRegistroEventos['minuto_evento'] < 0) | (dfRegistroEventos['minuto_evento'] > 130)
dfRegistroEventos.loc[minutos_inval, 'minuto_evento'] = np.nan

#Reiniciar el index para poder usarlo en la organización de los eventos como una columna
dfRegistroEventos = dfRegistroEventos.reset_index()

#Organizar los eventos por partido, ya que la interpolación entre partidos no tendría sentido y necesitamos que los valores de cada partido esten ordenados.
dfRegistroEventos = dfRegistroEventos.sort_values(
    ['index_partido', 'index_evento']
)

#Interpolar los minutos faltantes de cada partido
dfRegistroEventos['minuto_evento'] = (
    dfRegistroEventos.groupby('index_partido')['minuto_evento']
    .transform(lambda x: x.interpolate(method='linear'))
)

#Alternativa de respaldo: Si el primer o el último evento de un partido era NaN, 
# la interpolación lineal no puede encontrar un límite. 
# Aplicamos relleno hacia adelante o hacia atrás por si acaso.
dfRegistroEventos['minuto_evento'] = (
    dfRegistroEventos.groupby('index_partido')['minuto_evento']
    .transform(lambda x: x.ffill().bfill())
)

#Redondear los minutos resultantes a números enteros (ya que los minutos de los eventos son números discretos)
dfRegistroEventos['minuto_evento'] = dfRegistroEventos['minuto_evento'].round().astype(int)

#Volver a setear el index_evento como índice de la tabla
dfRegistroEventos = dfRegistroEventos.set_index('index_evento')

print(f"NaNs restantes: {dfRegistroEventos['minuto_evento'].isna().sum()}")
print(f"Minuto Max en dataset: {dfRegistroEventos['minuto_evento'].max()}")
print(f"Minuto Min dataset: {dfRegistroEventos['minuto_evento'].min()}")

# #### Dataframe Partidos:

#Outliers de entradas de marcador
plt.figure(figsize=(8, 5))
sns.scatterplot(
    data=Partidos.reset_index(drop=True), 
    x='marcador_local', 
    y='marcador_visitante', 
    alpha=0.6, 
    s=100, 
    color='darkgreen'
)
plt.title('Verificación de integridad del marcador: Goles del equipo local frente al visitante')
plt.xlabel('Goals por Equipo Local')
plt.ylabel('Goals por Equipo Visitante')
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()

#Revisar escritura de ciudades
plt.figure(figsize=(10, 5))
Partidos['ciudad_partido'].value_counts().head(20).plot(kind='barh', color='teal')
plt.gca().invert_yaxis()
plt.title('Las 16 ciudades coincidentes (revise si hay grafías casi idénticas o errores tipográficos)')
plt.xlabel('Número de partidos organizados')
plt.tight_layout()
plt.show()

print(Partidos['pais_partido'].value_counts().to_markdown())

#Estandarizar
df_clean = Partidos.copy()
df_clean['prorroga_clean'] = df_clean['prorroga'].astype(str).str.lower().str.strip()

#Categorizar los outcomes de los partidos
conditions = [
    # Caso A: Penales
    (df_clean['penalty_local'] > 0) | (df_clean['penalty_visitante'] > 0),
    # Caso B: Tiempo Extra pero no llego a penales
    df_clean['prorroga_clean'].isin(['si', 'yes', '1', 'true']),
    # Caso C: Tiempo Regular
    df_clean['prorroga_clean'].isin(['no', '0', 'false', 'nan', 'none']) | df_clean['prorroga'].isna()
]

choices = ['Decidido por Penales (120m+)', 'Decidido en Tiempo Extra (120m)', 'Decidido en Tiempo Regular (90m)']
df_clean['outcome_type'] = np.select(conditions, choices, default='Tiempo Regular (90m)')

summary_table = df_clean['outcome_type'].value_counts().to_frame('Partidos Totales')
summary_table['Porcentage'] = (summary_table['Partidos Totales'] / len(df_clean) * 100).round(1).astype(str) + '%'

print(summary_table.to_markdown())


print(Partidos['ronda'].unique())

#Strip whitespace/espacios 
for col in ['pais_partido', 'ronda', 'prorroga']:
    if col in Partidos.columns:
        Partidos[col] = Partidos[col].astype(str).str.strip()

# 2. Print Summary Diagnoses
print("--- Rondas únicas identificadas ---")
print(Partidos['ronda'].value_counts())

print("\n--- Conteo Tiempo Extra ---")
print(Partidos['prorroga'].value_counts(dropna=False))

print("\n--- Valores faltantes por columna ---")
print(Partidos[['fecha_partido', 'pais_partido', 'ronda', 'prorroga']].isna().sum())


# #### Dataframe Jugadores

#Integridad de Posiciones (Revisar si hay varios posiciones escrito de forma similar)
#Borrar Whitespace para evitar nombres duplicados escondidos
df_jug = jugadores.copy()
df_jug['posicion'] = df_jug['posicion'].astype(str).str.strip().str.upper()

#Verificar la exposición total a la métrica en todas sus designaciones de puesto.
position_integrity = df_jug.groupby('posicion')[['goles', 'asistencias', 'paradas', 'goles_concedidos']].sum()
print(position_integrity.to_markdown())

#Valores atípicos extremos y sesgo de valoración
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Plot A: Check for scale discrepancies in Market Value
df_jug = jugadores.reset_index(drop=True)
sns.histplot(data=df_jug, x='valor_mercado', kde=True, log_scale=False, ax=axes[0], color='darkblue')
axes[0].set_title('Distribución del valor de mercado')
axes[0].set_xlabel('Market Value')

# Plot B: Check for rating validation issues
sns.histplot(data=df_jug, x='calificacion_media', kde=True, ax=axes[1], color='purple', bins=20)
axes[1].set_title('Distribución de la calificación promedio de los partidos')
axes[1].set_xlabel('Calificación Media')

plt.tight_layout()
plt.show()

# ##### Calificación Media de 0?? (Confirmar si los jugadores jugaron o no (Reemplazar 0 con Nan))
# ##### Jugadores con valor de mercado 0??

# Check if the 0.0 ratings are just players who didn't play
zero_ratings = jugadores[jugadores['calificacion_media'] == 0]
print(f"Number of players with a 0.0 rating: {len(zero_ratings)}")
print("Max minutes played by a 0.0 rated player:", zero_ratings['minutos_jugados'].max())

# Check how many players have a 0 market value
zero_values = jugadores[jugadores['valor_mercado'] == 0]
print(f"Number of players with 0 market value: {len(zero_values)}")

player_zero_val = jugadores[jugadores['valor_mercado'] == 0]
print("=== EL JUGADOR CON VALOR DE MERCADO CERO ===")
print(player_zero_val[['seleccion_nacional', 'posicion']].to_markdown())

print("\n" + "="*50 + "\n")

cameo_anomaly = jugadores[(jugadores['calificacion_media'] == 0) & (jugadores['minutos_jugados'] == 2)]
print("=== Los jugadores que jugaron 2 minutos con 0.0 rating ===")
print(cameo_anomaly[['seleccion_nacional', 'posicion', 'minutos_jugados']].to_markdown())

print("\n" + "="*50 + "\n")

inactive_players = jugadores[(jugadores['calificacion_media'] == 0) & (jugadores['minutos_jugados'] == 0)]
print(f"=== Muestra del otro {len(inactive_players)} JUGADORES INACTIVOS (0 MINUTOS, VALORACIÓN 0,0) ===")
print(inactive_players[['seleccion_nacional', 'posicion']].head(5).to_markdown())


jugadores['calificacion_media'] = jugadores['calificacion_media'].replace(0, np.nan)
#Inputacion por regresion basada en la correlación con las estadísticas de goles, asistencias, tarjetas
#amarillas y rojas, paradas o goles concedidos (Consejo: distinga el caso de porteros y otras posiciones)

from sklearn.linear_model import LinearRegression

def imputar_calificacion_por_posicion(jugadores):
    jugadores = jugadores.copy()
    #Separar predicciones por posición
    pred_porteros = [
        'tarjetas_amarillas',
        'tarjetas_rojas',
        'paradas',
        'goles_concedidos'
    ]

    pred_campo = [
        'goles',
        'asistencias',
        'tarjetas_amarillas',
        'tarjetas_rojas'
    ]

    #Identificación de arqueros, buscando en la columna de posición si el string es igual a GK o no, diferenciando jugadores de campo al arquero.
    es_portero = (
        jugadores['posicion']
        .astype('string')
        .str.strip()
        .str.upper()
        .eq('GK')
        .fillna(False)
    )

    grupos = [
        (es_portero, pred_porteros),
        (~es_portero, pred_campo)
    ]

    for mascara, predictores in grupos:

        #Datos de entrenamiento usando todos los predictores
        train = jugadores.loc[mascara].dropna(
            subset=['calificacion_media'] + predictores
        )

        #Filas sin rating pero con los demas predictores (las filas que queremos imputar)
        pendientes = jugadores.loc[mascara].loc[
            jugadores.loc[mascara, 'calificacion_media'].isna()
        ]

        pendientes = pendientes.dropna(subset=predictores)

        #Se debe entrenar el modelo unicamente si se tiene suficiente información (condicional por si acaso) 
        if len(train) > len(predictores):

            modelo = LinearRegression()

            modelo.fit(
                train[predictores],
                train['calificacion_media']
            )

            if not pendientes.empty:
                predicciones = modelo.predict(
                    pendientes[predictores]
                )

                jugadores.loc[
                    pendientes.index, 'calificacion_media'
                ] = predicciones

    return jugadores

jugadores_original = jugadores.copy()
jugadores = imputar_calificacion_por_posicion(jugadores)

###REEMPLAZAR VAlOR DE MERCADO CERO CON INPUTACION
jugadores['valor_mercado'] = jugadores['valor_mercado'].replace(0, np.nan)
#Inputacion por media del equipo nacional
#Inputacion por media del equipo nacional
for col in ['valor_mercado']:
    medias = jugadores.groupby('seleccion_nacional')[col].transform('mean')
    jugadores[col] = jugadores[col].fillna(medias)

#Lógica del tiempo de juego
violations = jugadores[jugadores['partidos_jugados'] > jugadores['partidos_seleccion']]
print(f"Número de jugadores con infracciones de la lógica jugadores límite de partidos internacionales en su carrera: {len(violations)}")

if not violations.empty:
    # The player names will automatically appear as the row labels on the left
    print(violations[['seleccion_nacional', 'partidos_seleccion', 'partidos_jugados']].to_markdown())
else:
    print("No se encontraron infracciones lógicas relacionadas con los límites de carrera.")


#Actualizar Career Caps
jugadores['partidos_seleccion'] = jugadores[['partidos_seleccion', 'partidos_jugados']].max(axis=1)

violations = jugadores[jugadores['partidos_jugados'] > jugadores['partidos_seleccion']]
print(f"Número de jugadores con infracciones de la lógica jugadores límite de partidos internacionales en su carrera: {len(violations)}")


import os
from pathlib import Path

print("\n=== Exportar Datasets a Excel ===")

try:
    repo_root = Path(__file__).resolve().parent.parent
    export_dir = repo_root / "datos" / "procesado"
    export_dir.mkdir(parents=True, exist_ok=True)

    partidos_path = export_dir / 'partidosWC26MIO.xlsx'
    eventos_path = export_dir / 'eventosWC26MIO.xlsx'
    jugadores_path = export_dir / 'jugadoresWC2026MIO.xlsx'

    #Partidos
    Partidos.to_excel(partidos_path, index=True, index_label='index_partido')
    print("'partidosWC26MIO.xlsx' creado")

    #Eventos
    dfRegistroEventos.to_excel(eventos_path, index=True, index_label='index_evento')
    print("'eventosWC26MIO.xlsx' creado")

    #Jugadores
    jugadores.to_excel(jugadores_path, index=True, index_label='nombre_jugador')
    print("'jugadoresWC2026MIO.xlsx' creado")
    
    print("\n Exportado exitosamente")

except Exception as e:
    print(f"Error: {e}")
