# MTG Card Finder

Aplicación web para buscar cartas de *Magic: The Gathering* combinando filtros avanzados: nombre, colores, identidad de color, tipos, habilidades, coste de maná, fuerza y resistencia. Pensada para localizar una carta cuando no se recuerda su nombre, solo algunas de sus características.

Proyecto Intermodular de 2.º de Desarrollo de Aplicaciones Web (DAW).

Los datos de las cartas proceden de [MTGJSON](https://mtgjson.com).

## Estado del proyecto

El proyecto está en desarrollo. Este repositorio se actualiza con cada avance.

| Parte | Estado |
|---|---|
| Base de datos (16 tablas en MySQL) | Implementada |
| Importador de MTGJSON (Python) | Implementado y probado con las 869 ediciones |
| Backend PHP: búsqueda con filtros, orden y paginación | Implementado |
| Backend PHP: detalle de carta | Implementado |
| Frontend: panel de filtros y resultados con paginación | En desarrollo |
| Frontend: filtros de tipo, habilidades e identidad de color, y detalle de carta | Previsto |
| Despliegue | Previsto |
| Ampliaciones opcionales (cuentas, historial, favoritos) | Fuera del alcance del MVP |

## Arquitectura

```
MTGJSON → importador (Python) → MySQL → backend (PHP) → frontend (HTML, CSS, Bootstrap, JavaScript)
```

- Las búsquedas se hacen sobre la base de datos propia, nunca sobre el archivo JSON de origen.
- Se distingue entre **CARTA** (la carta lógica, identificada por su Oracle ID) e **IMPRESION** (cada aparición de esa carta en una edición). Los resultados devuelven cada carta una sola vez, aunque tenga muchas impresiones.
- El backend usa consultas preparadas (PDO) y valida los parámetros recibidos.

## Estructura del repositorio

```
mtg-card-finder/
├── backend/      Endpoints PHP (conexion.php, buscar.php, detalle.php)
├── database/     Esquema SQL y datos iniciales
├── frontend/     Página web (index.html) y módulos JavaScript
├── python/       Importador de MTGJSON y scripts de análisis de los datos
├── .env.example  Plantilla de configuración (sin credenciales)
└── requirements.txt
```

## Puesta en marcha

### Requisitos

- MySQL (el proyecto usa el puerto 3307 en su configuración local).
- PHP 8 con la extensión `pdo_mysql`.
- Python 3.
- El archivo `AllPrintings.json` de [MTGJSON](https://mtgjson.com/downloads/all-files), que no se incluye en el repositorio por su tamaño.

### Pasos

1. **Configurar las credenciales.** Copia `.env.example` como `.env` y rellena tus datos. El archivo `.env` no se sube al repositorio.

2. **Crear la base de datos.** En MySQL, ejecuta en este orden:

   ```
   database/schema.sql
   database/datos_iniciales.sql
   ```

3. **Instalar las dependencias de Python:**

   ```
   pip install -r requirements.txt
   ```

4. **Importar los datos.** Guarda `AllPrintings.json` en la carpeta `data/` y ejecuta:

   ```
   python python/prueba.py
   ```

   Por defecto importa los sets indicados en la constante `SETS_A_IMPORTAR`; con una lista vacía importa todos. El importador se puede repetir sin duplicar datos.

5. **Arrancar el servidor de pruebas.** Desde la raíz del proyecto:

   ```
   php -S localhost:8000
   ```

6. **Abrir la aplicación:** [http://localhost:8000/frontend/index.html](http://localhost:8000/frontend/index.html)

## API del backend

### `GET backend/buscar.php`

Devuelve una página de cartas que cumplen todos los filtros indicados, con el total de resultados. Todos los parámetros son opcionales.

| Parámetro | Descripción |
|---|---|
| `nombre` | Texto contenido en el nombre |
| `colores`, `modo_color` | Colores separados por comas (`Verde,Azul`). Modo `contiene` (por defecto) o `exacto` |
| `identidad`, `modo_identidad` | Igual que los colores, aplicado a la identidad de color |
| `tipo`, `subtipo`, `supertipo` | Un valor de cada característica |
| `habilidades` | Habilidades separadas por comas; la carta debe tenerlas todas |
| `mv_min`, `mv_max` | Valor de maná mínimo y máximo |
| `fuerza_min`, `fuerza_max`, `resistencia_min`, `resistencia_max` | Solo se comparan los valores numéricos |
| `sin_coste`, `coste_x` | `1` para cartas sin coste de maná o con X en el coste |
| `coste_W`, `coste_U`, `coste_B`, `coste_R`, `coste_G` | Mínimo de símbolos de ese color en el coste |
| `orden`, `direccion` | `nombre` o `valor_mana`; `asc` o `desc` |
| `pagina` | Número de página (20 resultados por página) |

### `GET backend/detalle.php?id=ID`

Devuelve los datos completos de una carta, sus características (colores, identidad de color, tipos, subtipos, supertipos y habilidades) y sus impresiones.

## Decisiones de diseño

- La fuerza y la resistencia se guardan como texto, porque algunas cartas usan valores como `*`. Los filtros solo comparan los valores numéricos y la ausencia de valor no se trata como cero.
- En las cartas de varias caras se usan las características de la primera cara. Las habilidades se guardan a nivel de carta.
- Las credenciales se leen de un archivo `.env` que no se publica.

## Tecnologías

HTML, CSS, Bootstrap 5, JavaScript, PHP, MySQL, Python, Git y GitHub.