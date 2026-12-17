import json
import re
from collections import Counter

RUTA_JSON = r"E:\AAClase\Proyecto intermodular\mtg-card-finder\data\AllPrintings.json"

with open(RUTA_JSON, "r", encoding="utf-8") as archivo:
    datos = json.load(archivo)

contador = Counter()

for conjunto in datos["data"].values():
    for carta in conjunto.get("cards", []):
        coste = carta.get("manaCost")
        if coste:
            for simbolo in re.findall(r"\{([^}]+)\}", coste):
                contador[simbolo] += 1

for simbolo, cantidad in sorted(contador.items(), key=lambda x: -x[1]):
    print(f"{simbolo:10} {cantidad}")