import json
import re
import mysql.connector


# ==========================================
# CONFIGURACIÓN
# ==========================================

import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

RUTA_JSON = RAIZ / "data" / "AllPrintings.json"
SETS_A_IMPORTAR = ["10E"]   # lista vacía = importar todos
LAYOUTS_TRANSFORMABLES = {
    "transform",
    "modal_dfc",
    "meld",
    "flip"
    }
LAYOUTS_DIVIDIDOS = {
    "split",
    "aftermath"
    }
COLORES = {
    "W": "Blanco",
    "U": "Azul",
    "B": "Negro",
    "R": "Rojo",
    "G": "Verde"
}

TIPOS = {
    "Artifact": "Artefacto",
    "Creature": "Criatura",
    "Enchantment": "Encantamiento",
    "Instant": "Instantáneo",
    "Land": "Tierra",
    "Planeswalker": "Planeswalker",
    "Sorcery": "Conjuro",
    "Battle": "Batalla"
}


# ==========================================
# TRANSFORMACIONES
# ==========================================

def transformar_tipo(tipo):
    return TIPOS.get(tipo, tipo)


def transformar_color(color):
    return COLORES.get(color, color)


# ==========================================
# ANÁLISIS DEL COSTE DE MANÁ
# ==========================================

def analizar_coste(mana_cost):

    if not mana_cost:
        return []

    componentes = []

    simbolos = re.findall(r"\{([^}]+)\}", mana_cost)

    for simbolo in simbolos:

        # Maná genérico
        if simbolo.isdigit():

            componentes.append({
                "tipo": "GENERICO",
                "simbolo": simbolo,
                "cantidad": int(simbolo)
            })

        # Maná de color
        elif simbolo in ["W", "U", "B", "R", "G"]:

            componentes.append({
                "tipo": "COLOR",
                "simbolo": simbolo,
                "cantidad": 1
            })

        # Maná incoloro
        elif simbolo == "C":

            componentes.append({
                "tipo": "INCOLORO",
                "simbolo": simbolo,
                "cantidad": 1
            })

        # Maná variable
        elif simbolo == "X":

            componentes.append({
                "tipo": "VARIABLE",
                "simbolo": simbolo,
                "cantidad": 1
            })

        # Maná nevado
        elif simbolo == "S":

            componentes.append({
                "tipo": "NIEVE",
                "simbolo": simbolo,
                "cantidad": 1
            })

        # Maná pirexiano
        elif "/P" in simbolo:

            componentes.append({
                "tipo": "PIREXIANO",
                "simbolo": simbolo,
                "cantidad": 1
            })

        # Maná híbrido (G/W, 2/R, C/U...)
        elif "/" in simbolo:

            componentes.append({
                "tipo": "HIBRIDO",
                "simbolo": simbolo,
                "cantidad": 1
            })

        # Otros símbolos especiales
        else:

            componentes.append({
                "tipo": "ESPECIAL",
                "simbolo": simbolo,
                "cantidad": 1
            })

    return componentes


# ==========================================
# CARTA
# ==========================================

def buscar_carta_por_oracle_id(conexion, oracle_id):

    cursor = conexion.cursor()

    sql = """
        SELECT id
        FROM CARTA
        WHERE oracle_id = %s
    """

    cursor.execute(sql, (oracle_id,))

    resultado = cursor.fetchone()

    cursor.close()

    if resultado:
        return resultado[0]

    return None


def obtener_o_crear_carta(conexion, carta):

    oracle_id = carta.get("identifiers", {}).get("scryfallOracleId")

    if not oracle_id:
        raise ValueError(
            f"La carta '{carta.get('name')}' no tiene scryfallOracleId"
        )

    carta_id = buscar_carta_por_oracle_id(
        conexion,
        oracle_id
    )

    if carta_id:
        return carta_id

    cursor = conexion.cursor()

    nombre = carta.get("name")
    mana_cost = carta.get("manaCost")
    mana_value = carta.get("manaValue", 0)
    texto = carta.get("text")
    power = carta.get("power")
    toughness = carta.get("toughness")

    es_transformable = carta.get("layout") in LAYOUTS_TRANSFORMABLES
    es_dividida = carta.get("layout") in LAYOUTS_DIVIDIDOS

    sql = """
        INSERT INTO CARTA (
            oracle_id,
            nombre,
            mana_cost,
            mana_value,
            texto,
            power,
            toughness,
            es_transformable,
            es_dividida
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    valores = (
        oracle_id,
        nombre,
        mana_cost,
        mana_value,
        texto,
        power,
        toughness,
        es_transformable,
        es_dividida
    )

    cursor.execute(sql, valores)

    carta_id = cursor.lastrowid

    cursor.close()

    return carta_id


# ==========================================
# COSTE DE MANÁ
# ==========================================

def insertar_coste_mana(conexion, carta_id, mana_cost):
    if not mana_cost:
        return

    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id
        FROM COSTE_MANA
        WHERE carta_id = %s
    """, (carta_id,))

    resultado = cursor.fetchone()

    if resultado:
        cursor.close()
        return

    cursor.execute("""
        INSERT INTO COSTE_MANA (carta_id)
        VALUES (%s)
    """, (carta_id,))

    coste_mana_id = cursor.lastrowid

    cursor.close()

    componentes = analizar_coste(mana_cost)

    cursor = conexion.cursor()

    for componente in componentes:
        cursor.execute("""
            INSERT INTO COMPONENTE_COSTE
            (coste_mana_id, tipo, simbolo, cantidad)
            VALUES (%s, %s, %s, %s)
        """, (
            coste_mana_id,
            componente["tipo"],
            componente["simbolo"],
            componente["cantidad"]
        ))

    cursor.close()


# ==========================================
# COLORES
# ==========================================

def obtener_o_crear_color(conexion, nombre):

    cursor = conexion.cursor()

    sql = """
        SELECT id
        FROM COLOR
        WHERE nombre = %s
    """

    cursor.execute(sql, (nombre,))

    resultado = cursor.fetchone()

    if resultado:

        color_id = resultado[0]

    else:

        sql_insert = """
            INSERT INTO COLOR (nombre)
            VALUES (%s)
        """

        cursor.execute(sql_insert, (nombre,))

        color_id = cursor.lastrowid

    cursor.close()

    return color_id


def insertar_colores(conexion, carta_id, carta):
    colores = carta.get("colors", [])

    for codigo_color in colores:
        color_id = obtener_o_crear_color(conexion, transformar_color(codigo_color))

        cursor = conexion.cursor()

        cursor.execute("""
            INSERT IGNORE INTO CARTA_COLOR (carta_id, color_id)
            VALUES (%s, %s)
        """, (carta_id, color_id))

        cursor.close()


def insertar_identidad_colores(conexion, carta_id, carta):
    color_identity = carta.get("colorIdentity", [])

    for codigo_color in color_identity:
        color_id = obtener_o_crear_color(conexion, transformar_color(codigo_color))

        cursor = conexion.cursor()

        cursor.execute("""
            INSERT IGNORE INTO CARTA_COLOR_IDENTITY (carta_id, color_id)
            VALUES (%s, %s)
        """, (carta_id, color_id))

        cursor.close()


# ==========================================
# TIPOS
# ==========================================

def obtener_o_crear_tipo(conexion, nombre):

    cursor = conexion.cursor()

    sql = """
        SELECT id
        FROM TIPO
        WHERE nombre = %s
    """

    cursor.execute(sql, (nombre,))

    resultado = cursor.fetchone()

    if resultado:

        tipo_id = resultado[0]

    else:

        sql_insert = """
            INSERT INTO TIPO (nombre)
            VALUES (%s)
        """

        cursor.execute(sql_insert, (nombre,))

        tipo_id = cursor.lastrowid

    cursor.close()

    return tipo_id


def insertar_tipos(conexion, carta_id, carta):

    tipos = carta.get("types", [])

    cursor = conexion.cursor()

    for tipo in tipos:

        nombre_tipo = transformar_tipo(tipo)

        tipo_id = obtener_o_crear_tipo(
            conexion,
            nombre_tipo
        )

        sql = """
            INSERT IGNORE INTO CARTA_TIPO (
                carta_id,
                tipo_id
            )
            VALUES (%s, %s)
        """

        cursor.execute(
            sql,
            (
                carta_id,
                tipo_id
            )
        )

    cursor.close()


# ==========================================
# SUBTIPOS
# ==========================================

def obtener_o_crear_subtipo(conexion, nombre):

    cursor = conexion.cursor()

    sql = """
        SELECT id
        FROM SUBTIPO
        WHERE nombre = %s
    """

    cursor.execute(sql, (nombre,))

    resultado = cursor.fetchone()

    if resultado:

        subtipo_id = resultado[0]

    else:

        sql_insert = """
            INSERT INTO SUBTIPO (nombre)
            VALUES (%s)
        """

        cursor.execute(sql_insert, (nombre,))

        subtipo_id = cursor.lastrowid

    cursor.close()

    return subtipo_id


def insertar_subtipos(conexion, carta_id, carta):

    subtipos = carta.get("subtypes", [])

    cursor = conexion.cursor()

    for subtipo in subtipos:

        subtipo_id = obtener_o_crear_subtipo(
            conexion,
            subtipo
        )

        sql = """
            INSERT IGNORE INTO CARTA_SUBTIPO (
                carta_id,
                subtipo_id
            )
            VALUES (%s, %s)
        """

        cursor.execute(
            sql,
            (
                carta_id,
                subtipo_id
            )
        )

    cursor.close()


# ==========================================
# SUPERTIPOS
# ==========================================

def obtener_o_crear_supertipo(conexion, nombre):

    cursor = conexion.cursor()

    sql = """
        SELECT id
        FROM SUPERTIPO
        WHERE nombre = %s
    """

    cursor.execute(sql, (nombre,))

    resultado = cursor.fetchone()

    if resultado:

        supertipo_id = resultado[0]

    else:

        sql_insert = """
            INSERT INTO SUPERTIPO (nombre)
            VALUES (%s)
        """

        cursor.execute(sql_insert, (nombre,))

        supertipo_id = cursor.lastrowid

    cursor.close()

    return supertipo_id


def insertar_supertipos(conexion, carta_id, carta):

    supertipos = carta.get("supertypes", [])

    cursor = conexion.cursor()

    for supertipo in supertipos:

        supertipo_id = obtener_o_crear_supertipo(
            conexion,
            supertipo
        )

        sql = """
            INSERT IGNORE INTO CARTA_SUPERTIPO (
                carta_id,
                supertipo_id
            )
            VALUES (%s, %s)
        """

        cursor.execute(
            sql,
            (
                carta_id,
                supertipo_id
            )
        )

    cursor.close()


# ==========================================
# HABILIDADES
# ==========================================

def obtener_o_crear_habilidad(conexion, nombre):

    cursor = conexion.cursor()

    sql = """
        SELECT id
        FROM HABILIDAD
        WHERE nombre = %s
    """

    cursor.execute(sql, (nombre,))

    resultado = cursor.fetchone()

    if resultado:

        habilidad_id = resultado[0]

    else:

        sql_insert = """
            INSERT INTO HABILIDAD (nombre)
            VALUES (%s)
        """

        cursor.execute(sql_insert, (nombre,))

        habilidad_id = cursor.lastrowid

    cursor.close()

    return habilidad_id


def insertar_habilidades(conexion, carta_id, carta):

    habilidades = carta.get("keywords", [])

    cursor = conexion.cursor()

    for habilidad in habilidades:

        habilidad_id = obtener_o_crear_habilidad(
            conexion,
            habilidad
        )

        sql = """
            INSERT IGNORE INTO CARTA_HABILIDAD (
                carta_id,
                habilidad_id
            )
            VALUES (%s, %s)
        """

        cursor.execute(
            sql,
            (
                carta_id,
                habilidad_id
            )
        )

    cursor.close()


# ==========================================
# SET
# ==========================================

def insertar_set(conexion, conjunto):

    cursor = conexion.cursor()

    codigo = conjunto.get("code")
    nombre = conjunto.get("name")

    sql_busqueda = """
        SELECT id
        FROM `SET`
        WHERE codigo = %s
    """

    cursor.execute(
        sql_busqueda,
        (codigo,)
    )

    resultado = cursor.fetchone()

    if resultado:

        set_id = resultado[0]

    else:

        sql_insert = """
            INSERT INTO `SET` (
                codigo,
                nombre
            )
            VALUES (%s, %s)
        """

        cursor.execute(
            sql_insert,
            (
                codigo,
                nombre
            )
        )

        set_id = cursor.lastrowid

    cursor.close()

    return set_id


# ==========================================
# IMPRESIÓN
# ==========================================

def insertar_impresion(conexion, carta_id, set_id, carta):

    cursor = conexion.cursor()

    uuid = carta.get("uuid")
    collector_number = carta.get("number")

    if not uuid:
        raise ValueError(
            f"La carta '{carta.get('name')}' no tiene UUID"
        )

    # Comprobar si ya existe
    sql_busqueda = """
        SELECT id
        FROM IMPRESION
        WHERE mtgjson_uuid = %s
    """

    cursor.execute(
        sql_busqueda,
        (uuid,)
    )

    resultado = cursor.fetchone()

    if resultado:

        impresion_id = resultado[0]

        cursor.close()

        return impresion_id

    sql = """
        INSERT INTO IMPRESION (
            carta_id,
            set_id,
            collector_number,
            mtgjson_uuid
        )
        VALUES (%s, %s, %s, %s)
    """

    cursor.execute(
        sql,
        (
            carta_id,
            set_id,
            collector_number,
            uuid
        )
    )

    impresion_id = cursor.lastrowid

    cursor.close()

    return impresion_id


# ==========================================
# CARGAR JSON
# ==========================================

with open(RUTA_JSON, "r", encoding="utf-8") as archivo:

    datos = json.load(archivo)


print("Archivo cargado correctamente.")

print("Claves principales del JSON:")
print(datos.keys())

print("Número de sets:")
print(len(datos["data"]))


# ==========================================
# CONEXIÓN MYSQL
# ==========================================

conexion = mysql.connector.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASS"),
    database=os.getenv("DB_NAME"),
)

print("Conexión realizada correctamente.")


# ==========================================
# IMPORTACIÓN DE TODOS LOS SETS
# ==========================================

total_impresiones = 0
total_errores = 0
total_sets = 0

for codigo_set, set_data in datos["data"].items():
    if SETS_A_IMPORTAR and codigo_set not in SETS_A_IMPORTAR:
        continue
    print("\n==========================================")
    print(f"IMPORTANDO SET: {codigo_set}")
    print("==========================================")

    try:
        # 1. Crear o recuperar SET
        set_id = insertar_set(
            conexion,
            set_data
        )

        print(f"Set: {set_data['name']}")
        print(f"ID del set: {set_id}")

        cartas = set_data.get("cards", [])

        print(
            f"Impresiones encontradas: {len(cartas)}"
        )

        procesadas_set = 0
        errores_set = 0

        for carta in cartas:

            nombre = carta.get(
                "name",
                "SIN NOMBRE"
            )
            cursor_sp = conexion.cursor()
            cursor_sp.execute("SAVEPOINT carta")
            try:
                oracle_id = carta.get("identifiers", {}).get("scryfallOracleId")

                ya_existia = (
                    buscar_carta_por_oracle_id(conexion, oracle_id)
                    is not None
                )
                # 2. CARTA
                carta_id = obtener_o_crear_carta(
                    conexion,
                    carta
                )
                # Las caras secundarias solo aportan su impresión
                if carta.get("side") not in (None, "a") and ya_existia:
                    insertar_impresion(
                        conexion,
                        carta_id,
                        set_id,
                        carta
                    )
                    procesadas_set += 1
                    continue

                # 3. COSTE
                mana_cost = carta.get("manaCost")

                if mana_cost:
                    insertar_coste_mana(
                        conexion,
                        carta_id,
                        mana_cost
                    )

                # 4. COLORES
                insertar_colores(
                    conexion,
                    carta_id,
                    carta
                )

                # 5. IDENTIDAD DE COLOR
                insertar_identidad_colores(
                    conexion,
                    carta_id,
                    carta
                )

                # 6. TIPOS
                insertar_tipos(
                    conexion,
                    carta_id,
                    carta
                )

                # 7. SUBTIPOS
                insertar_subtipos(
                    conexion,
                    carta_id,
                    carta
                )

                # 8. SUPERTIPOS
                insertar_supertipos(
                    conexion,
                    carta_id,
                    carta
                )

                # 9. HABILIDADES
                insertar_habilidades(
                    conexion,
                    carta_id,
                    carta
                )

                # 10. IMPRESIÓN
                insertar_impresion(
                    conexion,
                    carta_id,
                    set_id,
                    carta
                )

                procesadas_set += 1

            except Exception as e:
                cursor_sp.execute("ROLLBACK TO SAVEPOINT carta")
                errores_set += 1
            
                print(
                    f"ERROR procesando {nombre}:"
                )

                print(e)
            finally:
                cursor_sp.close()
        total_impresiones += procesadas_set
        total_errores += errores_set
        total_sets += 1

        # Guardar después de cada set
        conexion.commit()

        print(
            f"Set terminado: {procesadas_set} impresiones"
        )

        print(
            f"Errores en el set: {errores_set}"
        )

        print(
            f"Sets completados: {total_sets}"
        )

    except Exception as e:

        total_errores += 1

        print(
            f"ERROR IMPORTANDO EL SET {codigo_set}:"
        )

        print(e)

# ==========================================
# RESUMEN FINAL
# ==========================================

print("\n==========================================")
print("IMPORTACIÓN COMPLETA FINALIZADA")
print("==========================================")

print(
    f"Sets procesados: {total_sets}"
)

print(
    f"Impresiones procesadas: {total_impresiones}"
)

print(
    f"Errores totales: {total_errores}"
)

# ==========================================
# CERRAR CONEXIÓN
# ==========================================

conexion.close()

print("\nConexión cerrada.")