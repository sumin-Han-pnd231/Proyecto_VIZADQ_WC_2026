import os
import time
import requests
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

#Setup de los directorios
repo_root = Path(__file__).resolve().parent.parent
load_dotenv(repo_root / ".env")

processed_dir = repo_root / "datos" / "procesado"
processed_dir.mkdir(parents=True, exist_ok=True)

TOKEN = os.getenv("FOOTBALL_DATA_TOKEN")
BASE_URL = "https://api.football-data.org/v4"

def crear_sesion(token):
    sesion = requests.Session()
    sesion.headers.update({"X-Auth-Token": token})
    
    retry_strat = Retry(
        total=3,
        backoff_factor=2,  # esperar 2s, 4s, 8s entre retrys
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strat)
    sesion.mount("https://", adapter)
    sesion.mount("http://", adapter)
    return sesion

def extrct_json(endpoint, params=None):
    url = f"{BASE_URL}{endpoint}"
    respuesta = sesion.get(url, params=params, timeout=15)
    respuesta.raise_for_status()
    return respuesta.json()

sesion = crear_sesion(TOKEN)

#Extraer todos los equipos del mundial 2026 y sus jugadores
print("Extrayendo equipos de WC 2026...")
wc_data = extrct_json("/competitions/WC/teams", params={"season": 2026})

wc_jugadores = []
equipos = wc_data.get("teams", [])

for team in equipos:
    team_name = team.get("name")
    team_tla = team.get("tla")
    squad = team.get("squad", [])
    for player in squad:
        wc_jugadores.append({
            "id_jugador": player.get("id"),
            "nombre_jugador": player.get("name"),
            "fecha_nacimiento": player.get("dateOfBirth"),
            "nacionalidad": player.get("nationality"),
            "posicion": player.get("position"),
            "equipo": team_name,
            "equipo_codigo": team_tla
        })

df_wc_jugadores = pd.DataFrame(wc_jugadores)
wc_output_dir = processed_dir / "wc2026_api_jugadores.xlsx"
df_wc_jugadores.to_excel(wc_output_dir, index=False)
print(f"Guardado {len(df_wc_jugadores)} jugadores del Mundial atraves de {len(equipos)} equipos a {wc_output_dir.name}")

#Extraer los 5 mejores ligas
big5_ligas = {
    "PD": "La Liga (Spain)",
    "PL": "Premier League (England)",
    "BL1": "Bundesliga (Germany)",
    "SA": "Serie A (Italy)",
    "FL1": "Ligue 1 (France)"
}

big5_clubes = []
big5_rosters = []

for code, league_label in big5_ligas.items():
    time.sleep(7)  #Menos de 10 requests/min
    print(f"Extrayendo {league_label} ({code})...")
    league_data = extrct_json(f"/competitions/{code}/teams")
    
    for club in league_data.get("teams", []):
        club_name = club.get("name")
        short_name = club.get("shortName")
        tla = club.get("tla")
        
        big5_clubes.append({
            "liga_codigo": code,
            "liga_nombre": league_label,
            "club_id": club.get("id"),
            "equipo_club": club_name,
            "nombre_corto": short_name,
            "tla": tla
        })
        
        for player in club.get("squad", []):
            big5_rosters.append({
                "id_jugador": player.get("id"),
                "nombre_jugador": player.get("name"),
                "equipo_club": club_name,
                "nombre_corto": short_name,
                "liga_codigo": code,
                "liga_nombre": league_label
            })

df_big5_clubes = pd.DataFrame(big5_clubes)
df_big5_rosters = pd.DataFrame(big5_rosters)

clubs_output_dir = processed_dir / "big5_clubes_2026.xlsx"
with pd.ExcelWriter(clubs_output_dir) as writer:
    df_big5_clubes.to_excel(writer, sheet_name="Clubs", index=False)
    df_big5_rosters.to_excel(writer, sheet_name="Rosters", index=False)

print(f"Guardado {len(df_big5_clubes)} clubes Big 5 y {len(df_big5_rosters)} jugadores de clubes a {clubs_output_dir.name}")
print("Fin de Extracción de datos de API de Football-Data.org")


#############################
#EJERCICIO 3 y 4
#############################
import unicodedata
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import chisquare
repo_root = Path(__file__).resolve().parent.parent
processed_dir = repo_root / "datos" / "procesado"

#Cargar los datos
df_wc = pd.read_excel(processed_dir / "jugadoresWC26.xlsx")
df_api_jugadores = pd.read_excel(processed_dir / "wc2026_api_jugadores.xlsx")
df_big5_clubes = pd.read_excel(processed_dir / "big5_clubes_2026.xlsx", sheet_name="Clubs")
df_big5_rosters = pd.read_excel(processed_dir / "big5_clubes_2026.xlsx", sheet_name="Rosters")

def normalize_str(s): #Para los nombres de clubes
    if pd.isnull(s):
        return ""
    texto_str = str(s).strip().lower()
    norm_text = unicodedata.normalize('NFKD', texto_str)
    ascii_char = []
    for char in norm_text:
        if not unicodedata.combining(char):
            ascii_char.append(char)
    cleaned_str = "".join(ascii_char)
    for punc in [".", ",", "-", "'", "’"]:
        cleaned_str = cleaned_str.replace(punc, " ")
    cleaned_str = " ".join(cleaned_str.split())
    tokens_quitar = ["c f", "f c", "s s c", "u d", "r c d", "c a", "a c", "a s", "s c", "s v",
        "fc", "cf", "ac", "as", "sc", "sv", "ud", "rcd", "ca", "ssc", "ogc", "osc",
        "vfl", "vfb", "tsg", "fsv", "rb", "bsc", "club", "de", "del", "calcio", "hotspur", "united"]
    palabras = cleaned_str.split()
    filtered_words = []
    skip_next = False
    for i in range(len(palabras)):
        if skip_next:
            skip_next = False
            continue
        if i + 1 < len(palabras) and f"{palabras[i]} {palabras[i + 1]}" in tokens_quitar:
            skip_next = True
            continue
        if palabras[i] not in tokens_quitar:
            filtered_words.append(palabras[i])
    return " ".join(filtered_words)

#Fechas de Nacimiento
df_wc["nombre_norm"]=df_wc["nombre_jugador"].apply(normalize_str)
df_api_jugadores["nombre_norm"]=df_api_jugadores["nombre_jugador"].apply(normalize_str)

api_dob_mapa = {} #Diccionario para mapear nombres normalizados a fechas de nacimiento
for idx, row in df_api_jugadores.iterrows():
    key = row["nombre_norm"]
    if key != "" and key not in api_dob_mapa and pd.notna(row["fecha_nacimiento"]):
        api_dob_mapa[key] = row["fecha_nacimiento"]

df_wc["fecha_nacimiento"] = df_wc["nombre_norm"].map(api_dob_mapa)
matched_fecha = df_wc["fecha_nacimiento"].notna().sum()
print(f"Total de jugadores en jugadoresWC26.xlsx: {len(df_wc)}")
print(f"Fechas de nacimiento coincidentes: {matched_fecha} / {len(df_wc)} ({matched_fecha / len(df_wc) * 100:.1f}%)")

#Extraer mes y trimestre de nacimiento
df_dob = df_wc[df_wc["fecha_nacimiento"].notna()].copy()
df_dob["fecha_dt"] = pd.to_datetime(df_dob["fecha_nacimiento"], errors="coerce")
df_dob = df_dob[df_dob["fecha_dt"].notna()]

df_dob["mes_nacimiento"] = df_dob["fecha_dt"].dt.month
df_dob["trimestre"] = "Q" + df_dob["fecha_dt"].dt.quarter.astype(str)

'''Dentro el mundo de deporte, hay una creencia conocido como el Relative Age Effect (RAE), que sugiere que los jugadores nacidos en 
los primeros meses del año tienen una ventaja en el desarrollo físico y la selección temprana debido a que tienen más tiempo de madurar
y ser elegidos para equipos juveniles, esto podría llevar a una sobrerrepresentación de estos jugadores en niveles competitivos.
Por lo tanto, se espera que haya más jugadores nacidos en los primeros meses del año (enero, febrero, marzo) y menos en los últimos meses
(octubre, noviembre, diciembre).
Teniendo esto en cuenta, se puede realizar un análisis de la distribución de los meses de nacimiento de los jugadores y 
compararla con una distribución uniforme utilizando la prueba de Chi-cuadrado para determinar si hay una desviación significativa 
de la uniformidad (A traves de los 12 meses).'''

#Conteo de meses y prueba Chi-cuadrado contra distribucion uniforme
meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
conteo_meses = []
for m in range(1, 13):
    count = int((df_dob["mes_nacimiento"] == m).sum())
    conteo_meses.append(count)

total_valido = len(df_dob)
mes_esperado = [total_valido / 12.0] * 12
chi2_stat, p_val = chisquare(f_obs=conteo_meses, f_exp=mes_esperado)
#Si el valor de p es mayor que 0.05, no se rechaza la hipótesis nula de que la distribución es uniforme, lo que sugiere que no 
#hay evidencia suficiente para afirmar que los meses de nacimiento de los jugadores difieren significativamente de una 
#distribución uniforme.
#Pero si el valor de p es menor que 0.05, se rechaza la hipótesis nula, lo que indica que hay evidencia suficiente para afirmar
#que los meses de nacimiento de los jugadores difieren significativamente de una distribución uniforme, lo que podría respaldar 
#la existencia del efecto de edad relativa (RAE) en la selección de jugadores.

print(f"\nTest Chi-Cuadrado (uniformidad): chi2 = {chi2_stat:.2f}, p-valor = {p_val:.4e}")

print("\nEJERCICIO 3: DISTRIBUCIÓN DE FECHAS DE NACIMIENTO")
print(f"Jugadores analizados: {total_valido}")
for i in range(12):
    pct = (conteo_meses[i] / total_valido) * 100
    print(f"{meses[i]}: {conteo_meses[i]} jugadores ({pct:.2f}%)")

#Resumen trimestral + comparación de rendimiento (minutos_jugados, valor_mercado)
print("\nDistribución por Trimestre (Q1 = Ene-Mar ... Q4 = Oct-Dic):")
for q in ["Q1", "Q2", "Q3", "Q4"]:
    sub = df_dob[df_dob["trimestre"] == q]
    pct = (len(sub) / total_valido) * 100
    avg_mins = sub["minutos_jugados"].mean()
    avg_val = sub["valor_mercado"].mean()
    print(f"{q}: {len(sub)} jugadores ({pct:.1f}%) | Minutos medios: {avg_mins:.1f} | Valor mercado medio: {avg_val:,.0f}")

#Graficar
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
#Distribucion mensual nacimiento vs Baseline Esperado
colors_month = ["#1f77b4" if m in [1, 2, 3] else "#7f9eb2" for m in range(1, 13)]
bars = axes[0].bar(meses, conteo_meses, color=colors_month, edgecolor="black", alpha=0.9)
axes[0].axhline(total_valido / 12.0, color="#d62728", linestyle="--", linewidth=1.8,
                label=f"Distribución uniforme esperada ({total_valido / 12.0:.1f})")
axes[0].set_title(f"Nacimientos por Mes — Mundial 2026 (n = {total_valido})\nChi² = {chi2_stat:.2f}, p = {p_val:.4f}", fontweight="bold")
axes[0].set_ylabel("Número de jugadores")
axes[0].legend()

for bar in bars:
    h = bar.get_height()
    axes[0].text(bar.get_x() + bar.get_width() / 2, h + 1.5, f"{int(h)}", ha="center", va="bottom", fontsize=9)

#Share trimestral (%) vs 25% Baseline
quarters = ["Q1\n(Ene-Mar)", "Q2\n(Abr-Jun)", "Q3\n(Jul-Sep)", "Q4\n(Oct-Dic)"]
q_pcts = []
for q in ["Q1", "Q2", "Q3", "Q4"]:
    q_pcts.append((df_dob["trimestre"] == q).sum() / total_valido * 100)

q_colors = ["#1b4f72", "#2874a6", "#5dade2", "#aed6f1"]
q_bars = axes[1].bar(quarters, q_pcts, color=q_colors, edgecolor="black")
axes[1].axhline(25.0, color="#d62728", linestyle="--", linewidth=1.8, label="Esperado uniforme (25.0%)")
axes[1].set_title("Efecto de Edad Relativa por Trimestre (%)", fontweight="bold")
axes[1].set_ylabel("Porcentaje de jugadores (%)")
axes[1].set_ylim(0, max(q_pcts) + 6)
axes[1].legend()

for bar in q_bars:
    h = bar.get_height()
    axes[1].text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.1f}%", ha="center", va="bottom", fontsize=10, fontweight="bold")

plt.tight_layout()
chart_path = Path(__file__).resolve().parent / "ejercicio3_nacimientos.png"
plt.savefig(chart_path, dpi=300)
plt.show()
print(f"\nGráfico guardado en: {chart_path}")


#Ligas top 5 Ejercicio 4
club_a_liga = {}
for idx, row in df_big5_clubes.iterrows():
    liga = row["liga_nombre"]
    c_full = normalize_str(row["equipo_club"])
    c_short = normalize_str(row["nombre_corto"])
    if c_full != "":
        club_a_liga[c_full] = liga
    if c_short != "":
        club_a_liga[c_short] = liga

jugador_a_liga = {}
for idx, row in df_big5_rosters.iterrows():
    p_norm = normalize_str(row["nombre_jugador"])
    if p_norm != "":
        jugador_a_liga[p_norm] = row["liga_nombre"]

liga_asignada = []
for idx, row in df_wc.iterrows():
    club_norm = normalize_str(row["club_jugador"])
    nombre_norm = normalize_str(row["nombre_jugador"])

    if club_norm in club_a_liga:
        liga_asignada.append(club_a_liga[club_norm])
    elif nombre_norm in jugador_a_liga:
        liga_asignada.append(jugador_a_liga[nombre_norm])
    else:
        liga_asignada.append("Otras Ligas")

df_wc["liga_categoria"] = liga_asignada
df_wc["es_big5"] = df_wc["liga_categoria"] != "Otras Ligas"

print("\nTop 5 Ligas:")
print(df_wc["liga_categoria"].value_counts())

print("VERIFICACIÓN TOP 15 CLUBES EN 'OTRAS LIGAS'")
print(df_wc[df_wc["liga_categoria"] == "Otras Ligas"]["club_jugador"].value_counts().head(15))

#Resumen Metricas
total_2026 = len(df_wc)
big5_2026 = int(df_wc["es_big5"].sum())
other_2026 = total_2026 - big5_2026
pct_big5_2026 = (big5_2026 / total_2026) * 100

print("\nEJERCICIO 4: REPRESENTACIÓN DE LAS 5 GRANDES LIGAS (MUNDIAL 2026)")
print(f"Total jugadores Mundial 2026: {total_2026}")
print(f"Jugadores en las 5 Grandes Ligas: {big5_2026} ({pct_big5_2026:.2f}%)")
print(f"Jugadores en Otras Ligas: {other_2026} ({100 - pct_big5_2026:.2f}%)\n")

conteo_ligas = df_wc[df_wc["es_big5"]]["liga_categoria"].value_counts()
print("Desglose por cada una de las 5 Grandes Ligas:")
for league_name, count in conteo_ligas.items():
    print(f"  - {league_name}: {count} jugadores ({count / big5_2026 * 100:.1f}% del Big 5 | {count / total_2026 * 100:.1f}% del total)")

#Equipo Nacional y Big 5
equipo_resumen = df_wc.groupby("seleccion_nacional").agg(
    total_jugadores=("nombre_jugador", "count"),
    jugadores_big5=("es_big5", "sum")
).reset_index()
equipo_resumen["jugadores_otras"] = equipo_resumen["total_jugadores"] - equipo_resumen["jugadores_big5"]
equipo_resumen["pct_big5"] = (equipo_resumen["jugadores_big5"] / equipo_resumen["total_jugadores"]) * 100
equipo_resumen = equipo_resumen.sort_values(by=["pct_big5", "jugadores_big5"], ascending=[True, True])

print("\nTop 5 Selecciones con MAYOR % en Big 5:")
print(equipo_resumen.sort_values(by="pct_big5", ascending=False).head(5)[["seleccion_nacional", "jugadores_big5", "total_jugadores", "pct_big5"]])

print("\nTop 5 Selecciones con MENOR % en Big 5:")
print(equipo_resumen.sort_values(by="pct_big5", ascending=True).head(5)[["seleccion_nacional", "jugadores_big5", "total_jugadores", "pct_big5"]])

#VISUAL 1: Big 5 Resumen + Impacto Historico 2018-2026
fig, ax = plt.subplots(figsize=(10, 5.5))

#Representacion de las 5 Grandes Ligas (Mundial 2026)
leagues_ordered = conteo_ligas.index.tolist()
counts_ordered = conteo_ligas.values.tolist()
colors_b5 = ["#1b4f72", "#2874a6", "#3498db", "#5dade2", "#85c1e9"]

bars1 = ax.barh(leagues_ordered[::-1], counts_ordered[::-1], color=colors_b5[::-1], edgecolor="black")
ax.set_title("Jugadores del Mundial 2026 por Liga (Top 5 Europeo)", fontweight="bold", fontsize=12)
ax.set_xlabel("Número de jugadores convocados")
ax.set_xlim(0, max(counts_ordered) + 35)

for bar in bars1:
    w = bar.get_width()
    plt.text(w + 3, bar.get_y() + bar.get_height() / 2,
                 f"{int(w)} ({w / total_2026 * 100:.1f}%)", va="center", fontsize=10, fontweight="bold")

plt.tight_layout()
chart_b5_path = Path(__file__).resolve().parent / "ejercicio4_big5_historico.png"
plt.savefig(chart_b5_path, dpi=300)
plt.show()

# VISUAL 2: Todo equipo nacionales Breakdown (Big 5 vs Otras Ligas)
fig, ax = plt.subplots(figsize=(12, 14))

y_pos = np.arange(len(equipo_resumen))
ax.barh(y_pos, equipo_resumen["jugadores_big5"], color="#1f618d", edgecolor="black", height=0.75, label="5 Grandes Ligas")
ax.barh(y_pos, equipo_resumen["jugadores_otras"], left=equipo_resumen["jugadores_big5"],
        color="#d5dbdb", edgecolor="black", height=0.75, label="Otras Ligas")

ax.set_yticks(y_pos)
ax.set_yticklabels(equipo_resumen["seleccion_nacional"], fontsize=9)
ax.set_xlabel("Número de jugadores convocados")
ax.set_title("Distribución por Selección Nacional (48 Equipos): 5 Grandes Ligas vs. Otras Ligas", fontweight="bold", fontsize=13)
ax.set_xlim(0, equipo_resumen["total_jugadores"].max() + 4)
ax.legend(loc="lower right")

for i, row in enumerate(equipo_resumen.itertuples()):
    ax.text(row.total_jugadores + 0.4, i, f"{int(row.jugadores_big5)}/{int(row.total_jugadores)} ({row.pct_big5:.0f}%)",
            va="center", fontsize=8)

plt.tight_layout()
chart_teams_path = Path(__file__).resolve().parent / "ejercicio4_selecciones_big5.png"
plt.savefig(chart_teams_path, dpi=300)
plt.show()

print(f"\nGráficos guardados en:\n - {chart_b5_path}\n - {chart_teams_path}")


#############################################################
########### API OPENSTREETMAP ###############################
#############################################################
import time
import requests
import pandas as pd
from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import matplotlib.pyplot as plt

repo_root = Path(__file__).resolve().parent.parent
processed_dir = repo_root / "datos" / "procesado"
output_dir = Path(__file__).resolve().parent
processed_dir.mkdir(parents=True, exist_ok=True)


# 1. Crear sesión HTTP cumpliendo con la política de Nominatim (User-Agent obligatorio)
def create_osm_session():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Proyecto_VIZADQ_WC_2026_AcademicProject/1.0 (contact: kpleyend231@gmail.com)"
    })
    retry_strategy = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    return session


def geocode_stadium(session, stadium_name, city_or_country=""):
    url = "https://nominatim.openstreetmap.org/search"
    queries_to_try = []

    #Extrer nombre comercial de los estadioos que tienen paréntesis (ej: "Estadio Azteca (Ciudad de México)")
    if "(" in stadium_name and ")" in stadium_name:
        inside_parens = stadium_name.split("(")[1].split(")")[0].strip()
        if city_or_country:
            queries_to_try.append(f"{inside_parens}, {city_or_country}")
        queries_to_try.append(inside_parens)
    
    if city_or_country:
        queries_to_try.append(f"{stadium_name}, {city_or_country}")
    queries_to_try.append(stadium_name)

    for query in queries_to_try:
        time.sleep(1.2)  #Maximo 1 petición por segundo
        params = {
            "q": query,
            "format": "jsonv2",
            "limit": 1,
            "countrycodes": "us,ca,mx"  #Restringir búsqueda a Norteamérica
        }
        response = session.get(url, params=params, timeout=15)
        response.raise_for_status()
        results = response.json()

        if len(results) > 0:
            best_match = results[0]
            return {
                "latitud": float(best_match["lat"]),
                "longitud": float(best_match["lon"]),
                "osm_display_name": best_match.get("display_name", ""),
                "query_usada": query
            }

    return {"latitud": None, "longitud": None, "osm_display_name": "No encontrado", "query_usada": queries_to_try[0]}


if __name__ == "__main__":
    #Ajustar el nombre del fichero/columna según el Excel generado en el Bloque 1
    input_excel = processed_dir / "partidosWC26.xlsx"
    df_partidos = pd.read_excel(input_excel)

    #Extraer lista única de estadios (y ciudad/sede si existe la columna)
    stadium_col = "estadio"  # Cambiar si la columna se llama 'sede' o 'nombre_estadio'
    for candidate in ["estadio", "sede", "nombre_estadio"]:
        if candidate in df_partidos.columns:
            stadium_col = candidate
            break

if "goles_totales" not in df_partidos.columns:
    if "marcador_local" in df_partidos.columns and "marcador_visitante" in df_partidos.columns:
        df_partidos["goles_totales"] = df_partidos["marcador_local"].fillna(0) + df_partidos["marcador_visitante"].fillna(0)
    else:
        raise KeyError(f"No se encontraron columnas de goles en {df_partidos.columns.tolist()}")

#Obtener coordenadas desde caché o consultar OpenStreetMap Nominatim
coords_excel = processed_dir / "estadios_coordenadas.xlsx"

if coords_excel.exists():
    print(f"Cargando coordenadas cacheadas desde {coords_excel.name}...")
    df_estadios = pd.read_excel(coords_excel)
    missing_mask = df_estadios["latitud"].isna()

    if missing_mask.any():
        print(f"Reintentando geocodificación para {missing_mask.sum()} estadios faltantes...")
        session = create_osm_session()
        venue_info = {}
        for v_row in df_partidos[["estadio", "ciudad_partido", "pais_partido"]].dropna(subset=["estadio"]).drop_duplicates(subset=["estadio"]).itertuples():
            venue_info[v_row.estadio] = f"{v_row.ciudad_partido}, {v_row.pais_partido}"

        for idx, row in df_estadios[missing_mask].iterrows():
            estadio_actual = row["estadio"]
            ubicacion = venue_info.get(estadio_actual, "")
            geo = geocode_stadium(session, estadio_actual, ubicacion)
            print(f" - {estadio_actual} -> ({geo['latitud']}, {geo['longitud']})")
            df_estadios.at[idx, "latitud"] = geo["latitud"]
            df_estadios.at[idx, "longitud"] = geo["longitud"]
            df_estadios.at[idx, "osm_display_name"] = geo["osm_display_name"]

        df_estadios.to_excel(coords_excel, index=False)
else:
    unique_stadiums = df_partidos[stadium_col].dropna().unique()
    session = create_osm_session()
    stadium_records = []

    print(f"Geocodificando {len(unique_stadiums)} estadios del Mundial 2026 con OpenStreetMap...")
    for estadio in unique_stadiums:
        geo = geocode_stadium(session, estadio)
        print(f" - {estadio}: ({geo['latitud']}, {geo['longitud']})")
        stadium_records.append({
            stadium_col: estadio,
            "latitud": geo["latitud"],
            "longitud": geo["longitud"],
            "osm_display_name": geo["osm_display_name"]
        })

    df_estadios = pd.DataFrame(stadium_records)
    df_estadios.to_excel(coords_excel, index=False)
    print(f"Coordenadas guardadas en: {coords_excel}")

#Cruzar partidos con coordenadas y agregar métricas por estadio
df_merged = pd.merge(df_partidos, df_estadios, on=stadium_col, how="left")
df_agg = (
    df_merged.groupby([stadium_col, "latitud", "longitud"], as_index=False)
    .agg(
        partidos_jugados=(stadium_col, "count"),
        goles_marcados=("goles_totales", "sum")
    )
)
df_agg["goles_por_partido"] = (df_agg["goles_marcados"] / df_agg["partidos_jugados"]).round(2)
df_agg = df_agg.sort_values(by=["goles_marcados", "partidos_jugados"], ascending=[True, True])

print("\nRESUMEN POR ESTADIO (OPENSTREETMAP)")
print(df_agg.sort_values(by="goles_marcados", ascending=False).to_string(index=False))

# Verificar si algún estadio quedó sin coordenadas
missing_coords = df_estadios[df_estadios["latitud"].isna()]
if len(missing_coords) > 0:
    print("\nATENCIÓN: Estadios sin coordenadas encontradas:")
    print(missing_coords[stadium_col].tolist())

# 4. Generar Mapa Interactivo con OpenStreetMap (Plotly)
import plotly.express as px

df_valid_map = df_agg.dropna(subset=["latitud", "longitud"]).copy()
df_valid_map["estadio_corto"] = df_valid_map[stadium_col].str.replace(" Stadium", "", regex=False)

fig_map = px.scatter_map(
    df_valid_map,
    lat="latitud",
    lon="longitud",
    size="partidos_jugados",
    color="goles_marcados",
    hover_name=stadium_col,
    text="estadio_corto",
    hover_data={
        "latitud": ":.4f",
        "longitud": ":.4f",
        "partidos_jugados": True,
        "goles_marcados": True,
        "goles_por_partido": True,
        "estadio_corto": False
    },
    size_max=34,
    zoom=3.0,
    center={"lat": 36.5, "lon": -97.5},
    color_continuous_scale="YlOrRd",
    map_style="open-street-map",
    labels={
        "partidos_jugados": "Partidos jugados",
        "goles_marcados": "Goles marcados",
        "goles_por_partido": "Goles / partido"
    },
    title="Distribución Geográfica de Sedes — Mundial FIFA 2026 (OpenStreetMap)"
)

fig_map.update_traces(textposition="top center", textfont=dict(size=10, color="black"))
fig_map.update_layout(margin={"r": 0, "t": 50, "l": 0, "b": 0}, height=680)

html_map_path = output_dir / "ejercicio5_mapa_interactivo.html"
fig_map.write_html(html_map_path)
fig_map.show()
print(f"Mapa interactivo OpenStreetMap guardado en: {html_map_path}")

fig_bar, ax_bar = plt.subplots(figsize=(11, 7))

bars = ax_bar.barh(
    df_agg[stadium_col],
    df_agg["goles_marcados"],
    color="#2874a6",
    edgecolor="black",
    height=0.68
)
ax_bar.set_title("Goles Totales y Partidos Jugados por Estadio (Mundial 2026)", fontweight="bold", fontsize=12)
ax_bar.set_xlabel("Goles marcados", fontsize=10)
ax_bar.set_xlim(0, df_agg["goles_marcados"].max() + 9)
ax_bar.grid(axis="x", linestyle="--", alpha=0.4)

for bar, row in zip(bars, df_agg.itertuples()):
    w = bar.get_width()
    ax_bar.text(
        w + 0.4,
        bar.get_y() + bar.get_height() / 2,
        f"{int(w)} goles ({int(row.partidos_jugados)} part. | {row.goles_por_partido:.2f}/p)",
        va="center",
        fontsize=8.5,
        fontweight="bold"
    )

plt.tight_layout()
bar_output_path = output_dir / "ejercicio5_goles_estadios.png"
plt.savefig(bar_output_path, dpi=300)
plt.show()
print(f"\nGráfico de barras guardado en: {bar_output_path}")