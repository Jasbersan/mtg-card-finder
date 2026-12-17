import json

RUTA_JSON = r"E:\AAClase\Proyecto intermodular\mtg-card-finder\data\AllPrintings.json"

NOMBRES = {
    "Brisela, Voice of Nightmares",
    "Chittering Host",
    "Hanweir, the Writhing Township",
    "Mishra, Lost to Phyrexia",
    "Ragnarok, Divine Deliverance",
    "Titania, Gaea Incarnate",
    "Urza, Planeswalker",
}

with open(RUTA_JSON, "r", encoding="utf-8") as archivo:
    datos = json.load(archivo)

vistos = set()

for codigo, conjunto in datos["data"].items():
    for carta in conjunto.get("cards", []):
        nombre = carta["name"]
        if nombre in NOMBRES and nombre not in vistos:
            vistos.add(nombre)
            print(
                nombre,
                "| layout:", carta.get("layout"),
                "| side:", carta.get("side"),
                "| types:", carta.get("types"),
            )