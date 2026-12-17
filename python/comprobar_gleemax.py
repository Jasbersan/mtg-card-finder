import json

RUTA_JSON = r"E:\AAClase\Proyecto intermodular\mtg-card-finder\data\AllPrintings.json"

with open(RUTA_JSON, "r", encoding="utf-8") as archivo:
    datos = json.load(archivo)

for carta in datos["data"]["UNH"]["cards"]:
    if carta.get("name") == "Gleemax":
        print("==========================================")
        print("UUID:", carta.get("uuid"))
        print("Oracle ID:", carta.get("identifiers", {}).get("scryfallOracleId"))
        print("Mana value:", carta.get("manaValue"))