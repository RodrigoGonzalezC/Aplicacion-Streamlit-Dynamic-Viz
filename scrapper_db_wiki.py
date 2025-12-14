import requests
import pandas as pd
from bs4 import BeautifulSoup
import json
import time
import re
import unicodedata

BASE_URL = "https://dragonball.fandom.com/es/wiki/"

#Vamos a usar la API de Dragon Ball para obtener los nombres de los planetas
#Estos los usaremos para buscar en la wiki de Dragon Ball mas información sobre ellos

def get_planets_name():
    url = "https://dragonball-api.com/api/planets"
    response = requests.get(url).json()
    
    planets = response.get("items", response)  
    
    # Convert list of dicts into DataFrame
    df = pd.DataFrame(planets)
    planet_names = df["name"].tolist()
    return planet_names

print(get_planets_name())

#['Namek', 'Tierra', 'Vegeta', 'Freezer No. 79', 'Kanassa', 'Monmar', 'Yardrat', 'Kaiō del Norte', 'Makyo', 'Babari']
#Primero vamos a normalizar los nombres de los planetas para que coincidan con los de la wiki
def normalize_planet_name(name):
    # Normalizar acentos y macrones (ō → o)
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")

    # Reemplazos específicos
    name = name.replace("Freezer", "Freeza")
    name = name.replace("No.", "Nº")
    name = name.replace("Monmar", "Monmath")
    name = name.replace("Kaio del Norte", "Kaio")

    # Pasar a minúsculas
    name = name.lower()

    # Reemplazar espacios por "_"
    name = name.replace(" ", "_")

    # Eliminar caracteres no permitidos (dejamos letras, números, "_", y el símbolo "º")
    name = re.sub(r"[^a-z0-9_º]", "", name)

    # Capitalizar primera letra de cada bloque separado por "_"
    name = "_".join(part.capitalize() for part in name.split("_"))

    return name



planetas = get_planets_name()
normalized_planets = [normalize_planet_name(planet) for planet in planetas]
print(normalized_planets)

def get_planet_info(planet_name):
    print(f"Obteniendo información para el planeta: {planet_name}")
    #Vamos a sacar la información de la wiki de Dragon Ball, sera unicamente la historia del planeta, ya que es comun a todos los planetas
    url = BASE_URL + "Planeta_" + planet_name
    print(f"URL: {url}")

    html = requests.get(url).text
    soup = BeautifulSoup(html, "html.parser")

    historia_span = soup.find("span", {"id": "Historia"})
    if not historia_span:
        print("Si no hay historia usaremos la vista general")
        historia_span = soup.find("span", {"id": "Vista_general"})
        

    h2_tag = historia_span.find_parent("h2")
    parrafos = []

    for sibling in h2_tag.find_next_siblings():
        if sibling.name == "h2":  # hasta el próximo h2
            break
        if sibling.name == "p":  # solo los párrafos
            texto_limpio = sibling.get_text(separator=" ", strip=True)
            parrafos.append(texto_limpio)
    
    historia_texto = " ".join(parrafos)

    
    for i, p in enumerate(parrafos, 1):
        print(f"Párrafo {i}:\n{p}\n")
    
    df = pd.DataFrame([[planet_name,historia_texto]], columns=["Nombre","Historia"])
    
    return df

df_wiki = pd.DataFrame(columns=["Nombre","Historia"])
for planet in normalized_planets:
    df_wiki = pd.concat([df_wiki,get_planet_info(planet)], ignore_index=True)


print(df_wiki)

df_wiki.to_csv("planets_wiki_info.csv", index=False)