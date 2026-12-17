import json

RUTA_JSON = r"E:\AAClase\Proyecto intermodular\mtg-card-finder\data\AllPrintings.json"

with open(RUTA_JSON, "r", encoding="utf-8") as archivo:
    datos = json.load(archivo)

for carta in datos["data"]["ISD"]["cards"]:
    if carta["name"].startswith("Instigator Gang"):
        print("side:", carta.get("side"))
        print("faceName:", carta.get("faceName"))
        print("keywords:", carta.get("keywords"))
        print("oracle_id:", carta.get("identifiers", {}).get("scryfallOracleId"))
        print()