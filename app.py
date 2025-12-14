import streamlit as st
import numpy as np
import folium
import pandas as pd
import requests
from streamlit_folium import st_folium
from folium import plugins
from io import BytesIO
import matplotlib.pyplot as plt
import time
import json
from PIL import Image
import plotly.express as px

# -------------------------------------
# MAPA DE PLANETAS
# -------------------------------------

def assign_coordinates(df, radius=60, jitter=3, seed=42):

    np.random.seed(seed)
    n = len(df)
    angle_step = 2 * np.pi / n
    
    latitudes, longitudes = [], []
    
    for i, name in enumerate(df["name"]):
        angle = i * angle_step
        lat = np.cos(angle) * radius + np.random.uniform(-jitter, jitter)
        lon = np.sin(angle) * radius + np.random.uniform(-jitter, jitter)
        latitudes.append(lat)
        longitudes.append(lon)
    
    df["lat"] = latitudes
    df["lon"] = longitudes
    return df

def create_universe_map(df, background_image="universo_negro.jpg"):
    """
    Crea un mapa estilo 'universo' con fondo personalizado
    y planetas pequeños, redondos y con efecto hover.
    """

    m = folium.Map(location=[0,45], zoom_start=2, tiles=None)

    # Fondo negro o imagen personalizada (cubre todo el mapa)
    folium.raster_layers.ImageOverlay(
        image=background_image,
        bounds=[[-90,-180],[90,180]],  # cubrir todo el mundo
        opacity=1,
        interactive=False,
        cross_origin=False
    ).add_to(m)


    # Añadir planetas como iconos personalizados
    for _, row in df.iterrows():
        html = f"""
        <div style="width:220px; height:150px; overflow-y:auto;">
            <h4 style="margin:0; text-align:center;">{row['name']}</h4>
            <img src="{row['image']}" width="100" height="100"
                style="border-radius:50%; display:block; margin:5px auto;">
            <p style="font-size:12px; text-align:justify;">{row['description']}</p>
        </div>
        """
        iframe = folium.IFrame(html=html, width=240, height=170)
        popup = folium.Popup(iframe, max_width=250)

        folium.Marker(
            location=[row["lat"], row["lon"]],
            icon=folium.DivIcon(html=f"""
                <div style="text-align:center;">
                    <img src="{row['image']}" width="45" height="45"
                        style="border-radius:50%; transition: transform 0.2s;"
                        onmouseover="this.style.transform='scale(1.3)';"
                        onmouseout="this.style.transform='scale(1)';">
                    <div style="color:white; font-size:11px;">{row['name']}</div>
                </div>
            """),
            popup=popup
        ).add_to(m)

    return m

def get_planets():
    url = "https://dragonball-api.com/api/planets"
    response = requests.get(url).json()
    
    planets = response.get("items", response)  
    
    # Convert list of dicts into DataFrame
    df = pd.DataFrame(planets)
    return df



# -------------------------------------
# COMPARADOR DE PERSONAJES
# -------------------------------------
with open("characters.json", "r", encoding="utf-8") as f:
        characters = json.load(f)

# --- Función para radar chart ---
def radar_chart(characters, char_left_name, char_right_name):

    stats_keys = [
        "power",
        "health",
        "strike_attack",
        "strike_defense",
        "blast_attack",
        "blast_defense"
    ]

    selected = {}
    for c in characters:
        name = c.get("name")
        if name in [char_left_name, char_right_name] and name not in selected:
            selected[name] = c

    rows = []

    for name, c in selected.items():
        row = {"name": name}
        for stat in stats_keys:
            row[stat] = float(c["stats_percentages"].get(stat, 0))

        # cerrar polígono
        row["power_close"] = row["power"]
        rows.append(row)

    stats_keys_closed = stats_keys + ["power_close"]

    df = pd.DataFrame(rows)

    df_melt = df.melt(
        id_vars="name",
        value_vars=stats_keys_closed,
        var_name="stat",
        value_name="value"
    )

    df_melt["stat"] = df_melt["stat"].replace({"power_close": "power"})
    df_melt["value"] = df_melt["value"].round(2)

    color_map = {
        char_left_name: "#1f77b4",   # azul
        char_right_name: "#ff7f0e"   # naranja
    }


    fig = px.line_polar(
        df_melt,
        r="value",
        theta="stat",
        color="name",
        range_r=[0, 100],
        color_discrete_map=color_map
    )
    fig.update_traces(
        fill="toself",
        line=dict(width=3),
        hoverinfo="all",  # asegura que se muestre todo
        hovertemplate="<b>%{theta}</b><br>Valor: %{r:.2f}%<br>Personaje: %{fullData.name}<extra></extra>"
    )
    fig.update_layout(
        title="Comparador de estadísticas (%)",
        polar=dict(
            radialaxis=dict(range=[0, 100]),
            angularaxis=dict(
                categoryorder="array",
                categoryarray=stats_keys + ["power"]
            )
        )
    )
    return fig


# -------------------------------------
# CONFIGURACIÓN DE LA PÁGINA
# -------------------------------------

st.title("🌌 Universo Dragon Ball")

# Menú lateral
menu = st.sidebar.radio(
    "Selecciona una sección:",
    ["Mapa de planetas", "Personajes", "Comparador de personajes"]
)

st.header(menu)


df = get_planets()
df_info = pd.read_csv("planets_wiki_info.csv")
df_personajes = pd.read_csv("PERSONAJES_TRANSFORMACIONES.csv")

if menu == "Mapa de planetas":
    df = assign_coordinates(df, radius=60, jitter=3)
    m = create_universe_map(df)

    
    #st_folium(m, width=900, height=600)
    map_data = st_folium(m, width=900, height=600)

    if map_data and map_data.get("last_object_clicked"):
        coords = map_data["last_object_clicked"]
        lat, lon = coords["lat"], coords["lng"]

        # Buscar planeta por coordenadas
        planeta_row = df.loc[(df["lat"] == lat) & (df["lon"] == lon)]
        if not planeta_row.empty:
            planeta_seleccionado = planeta_row["name"].values[0]

            MAPEO_PLANETAS = {
            "Kaiō del Norte": "Kaio",
            "Freezer No. 79": "Freeza_Nº_79",
            "Monmar": "Monmath"
            }
            if planeta_seleccionado in MAPEO_PLANETAS:
                planeta_seleccionado = MAPEO_PLANETAS[planeta_seleccionado]


            print(f"Planeta seleccionado: {planeta_seleccionado}")
            # Buscar historia en el CSV
            historia = df_info.loc[df_info["Nombre"] == planeta_seleccionado, "Historia"].values
            if len(historia) > 0:
                st.subheader(f"Historia de {planeta_seleccionado}")
                st.write(historia[0])


elif menu == "Personajes":
    
    personajes = df_personajes["personaje"].unique()
    seleccionado = st.sidebar.selectbox("Elige un personaje:", personajes)

    # Mostrar imagen del personaje
    personaje_img = df_personajes.loc[df_personajes["personaje"] == seleccionado, "personaje_image"].iloc[0]
    st.image(personaje_img, caption=seleccionado, width=200)

    # Mostrar transformaciones
    st.subheader("Transformaciones")
    transformaciones = df_personajes[df_personajes["personaje"] == seleccionado]

    cols = st.columns(len(transformaciones) * 2)   # crear tantas columnas como transformaciones
    for i, (_, row) in enumerate(transformaciones.iterrows()):
        with cols[i*2]:
            st.image(row["trans_image"], caption=row["trans_name"], width=150)


elif menu == "Comparador de personajes":
    char_names = [c["name"] for c in characters]

    # --- Selectores de personajes ---
    col1, col2 = st.columns(2)
    with col1:
        char_left = st.selectbox("Personaje izquierda", char_names, index=0)
    with col2:
        char_right = st.selectbox("Personaje derecha", char_names, index=1)

    # --- Selector de tipo de stats ---
    stats_type = st.radio("Selecciona tipo de stats", ["base_stats", "max_stats"], horizontal=True)


    # --- Mostrar radar chart ---
    #radar_chart(characters, char_left, char_right)
    fig = radar_chart(characters, char_left, char_right)
    st.plotly_chart(fig, width="stretch")

    # --- Mostrar info de cada personaje en columnas ---
    col1, col2 = st.columns(2)

    for col, char_name in zip([col1, col2], [char_left, char_right]):
        with col:
            c = next(ch for ch in characters if ch["name"] == char_name)

            st.image(c["image_url"]["base"], width=500)

            st.image(c["rarity_image"], width=100)

            st.subheader(c["name"])

            # Stats
            #st.write(f"**{stats_type.replace('_',' ').title()}:**")
            #st.json(c[stats_type])
            stats_df = pd.DataFrame(list(c[stats_type].items()), columns=["Stat", "Valor"])
            stats_df["Valor"] = stats_df["Valor"].astype(int)
            stats_df["Stat"] = stats_df["Stat"].str.replace("_"," ").str.title()

            fig_stats = px.bar(
                stats_df,
                x="Valor",
                y="Stat",
                orientation="h",
                text="Valor",
                color="Stat"
            )
            fig_stats.update_layout(showlegend=False, height=400, xaxis_title="", yaxis_title="")
            st.plotly_chart(fig_stats, width="stretch")


            # Habilidades
            
            st.write("**Main Ability:**")
            if c.get("main_ability"):
                st.markdown(f"**{c['main_ability'].get('name','')}**\n\n{c['main_ability'].get('effect','')}")
            else:
                st.info("Este personaje no tiene Main Ability definida.")

            st.write("**Ultra Ability:**")
            if c.get("ultra_ability"):
                st.markdown(f"**{c['ultra_ability'].get('name','')}**\n\n{c['ultra_ability'].get('effect','')}")
            else:
                st.info("Este personaje no tiene Ultra Ability definida.")

            # Z-Abilities
            st.write("**Z-Abilities:**")
            for lvl, z in c["z_abilities"].items():
                st.markdown(f"- {lvl.capitalize()}: {z['effect']}")