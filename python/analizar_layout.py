import json
from collections import Counter

RUTA_JSON = r"E:\AAClase\Proyecto intermodular\mtg-card-finder\data\AllPrintings.json"

with open(RUTA_JSON, "r", encoding="utf-8") as archivo:
    datos = json.load(archivo)

contador = Counter()

for conjunto in datos["data"].values():
    for carta in conjunto.get("cards", []):
        contador[(
            carta.get("layout"),
            "faces" in carta,
            "side" in carta
        )] += 1

for (layout, tiene_faces, tiene_side), cantidad in sorted(
    contador.items(), key=lambda x: -x[1]
):
    print(f"{str(layout):20} faces={tiene_faces!s:6} side={tiene_side!s:6} {cantidad}")