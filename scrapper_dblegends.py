import requests
from bs4 import BeautifulSoup
import json
import time
import re

BASE_URL = "https://legends.dbz.space"

# Función para limpiar tabs y saltos de línea
def clean_text(text):
    return text.replace("\t", "").replace("\n", "").strip()

# Extraer texto de un selector
def get_text(soup, selector):
    element = soup.select_one(selector)
    if element:
        return clean_text(element.get_text())
    return ""

# Extraer atributo de un selector
def get_attr(soup, selector, attr):
    element = soup.select_one(selector)
    if element and element.has_attr(attr):
        return element[attr]
    return ""

# Extraer tags Z-ability
def extract_z_abilities(soup, selector):
    div = soup.select_one(selector)
    if not div:
        return {"tags": [], "effect": ""}
    tags = [clean_text(a.get_text()) for a in div.select("a")]
    effect = clean_text(div.get_text())
    return {"tags": tags, "effect": effect}

# Obtener HTML de una URL relativa
def get_html(path):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    r = requests.get(BASE_URL + path, headers=headers)
    r.raise_for_status()
    return r.text

# Obtener todos los links de personajes
def get_character_links():
    html = get_html("/characters/")
    soup = BeautifulSoup(html, "html.parser")
    links = [a["href"] for a in soup.select(".chara.list > a") if a.has_attr("href")]
    return links

# Obtener imagen de rareza
def get_rarity_image(rarity):
    rarity_map = {
        "ULTRA": "https://nah3ohdioj7ye3sh.dblgnds.channel.or.jp/information/en/img/common/rarity_3.png",
        "SPARKING": "https://nah3ohdioj7ye3sh.dblgnds.channel.or.jp/information/en/img/common/rarity_2.png",
        "EXTREME": "https://nah3ohdioj7ye3sh.dblgnds.channel.or.jp/information/en/img/common/rarity_1.png",
        "HERO": "https://nah3ohdioj7ye3sh.dblgnds.channel.or.jp/information/en/img/common/rarity_0.png"
    }
    return rarity_map.get(rarity, "")

def get_stats(stats):
    stat_names = [
        "power",
        "health",
        "strike_attack",
        "strike_defense",
        "blast_attack",
        "blast_defense"
    ]
    return {name: stats[i] for i, name in enumerate(stat_names)}

def get_images(soup):
    base_img = get_attr(soup, ".cutin.trs0.form0", "src")

    # Transformacion(puede no existir)
    try:
        transform_img = get_attr(soup, ".cutin.trs0.form1", "src")
        if not transform_img:
            transform_img = None
    except:
        transform_img = None

    return {
        "base": base_img,
        "transform": transform_img
    }



# Extraer info de un personaje
def get_character_info(path):
    html = get_html(path)
    soup = BeautifulSoup(html, "html.parser")

    name = get_text(soup, ".head.name.large.img_back > h1")
    rarity = get_text(soup, ".rarity")
    
    # Stats base y max
    base_stats = [get_attr(soup, f".row.lvlbreak.lvb1 > div:nth-of-type({i}) > div.val", "raw") for i in range(1,7)]
    max_stats  = [get_attr(soup, f".row.lvlbreak.lvb5000 > div:nth-of-type({i}) > div.val", "raw") for i in range(1,7)]

    #Porcentaje de las stats
    percentages = [get_attr(soup, f".row.lvlbreak.lvb1 > div:nth-of-type({i}) > div.bar > div.meter", "comp") for i in range(1,7)]

    # Habilidades principales
    main_ability = {
        "name": get_text(soup, "div.frm.form0 > .ability.medium"),
        "effect": get_text(soup, "div.frm.form0 > .ability_text.small")
    }

    # Habilidades Ultra
    ultra_ability_name = get_text(soup, "#charaultra + div.ability_text > .frm.form0 > span")
    ultra_ability_effect = get_text(soup, "#charaultra + div.ability_text > .frm.form0 > div")
    ultra_ability = {"name": ultra_ability_name, "effect": ultra_ability_effect} if ultra_ability_name else None

    # Z abilities
    z_abilities = {
        "one": extract_z_abilities(soup, ".zability.zI > div"),
        "two": extract_z_abilities(soup, ".zability.zII > div"),
        "three": extract_z_abilities(soup, ".zability.zIII > div"),
        "four": extract_z_abilities(soup, ".zability.zIV > div")
    }

    #image_url = get_attr(soup, ".cutin.trs0.form0", "src")


    character = {
        "name": name,
        "rarity": rarity,
        "rarity_image": get_rarity_image(rarity),
        "main_ability": main_ability,
        "ultra_ability": ultra_ability,
        "base_stats": get_stats(base_stats),
        "max_stats": get_stats(max_stats),
        "stats_percentages": get_stats(percentages),
        "z_abilities": z_abilities,
        "image_url": get_images(soup)
    }

    return character

# Función principal para extraer todos los personajes
def scrape_all_characters(save_file="characters.json"):
    links = get_character_links()
    characters = []
    for link in links:
        try:
            character = get_character_info(link)
            characters.append(character)
            print(f"Scraped: {character['name']}")
            time.sleep(0.5)  # para no saturar el servidor
        except Exception as e:
            print(f"Error scraping {link}: {e}")
    # Guardar JSON
    with open(save_file, "w", encoding="utf-8") as f:
        json.dump(characters, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(characters)} characters to {save_file}")

if __name__ == "__main__":
    scrape_all_characters()
