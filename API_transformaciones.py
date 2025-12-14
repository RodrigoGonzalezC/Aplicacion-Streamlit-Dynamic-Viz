import requests
import pandas as pd
from bs4 import BeautifulSoup
import json
import time
import re
import unicodedata


BASE_URL = "https://dragonball-api.com/api/characters"

all_characters = []

for i in range(1, 59):
    url = f"{BASE_URL}/{i}"
    response = requests.get(url).json()

    # Filtrar solo personajes con id y transformaciones
    if response.get("id") is not None and response.get("transformations"):
        personaje = {
            "name": response["name"],
            "image": response["image"],
            "transformations": [
                {"name": t["name"], "image": t["image"]}
                for t in response["transformations"]
                if t.get("name") and t.get("image")
            ]
        }
        all_characters.append(personaje)

# Convertir a DataFrame plano (una fila por transformación)
df = pd.DataFrame([
    {
        "personaje": p["name"],
        "personaje_image": p["image"],
        "trans_name": t["name"],
        "trans_image": t["image"]
    }
    for p in all_characters
    for t in p["transformations"]
])

df.to_csv("PERSONAJES_TRANSFORMACIONES.csv", index=False, encoding="utf-8")