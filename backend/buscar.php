<?php

require __DIR__ . '/conexion.php';

header('Content-Type: application/json; charset=utf-8');

$pagina    = max(1, (int)($_GET['pagina'] ?? 1));
$porPagina = 20;
$offset    = ($pagina - 1) * $porPagina;

$condiciones = [];
$params      = [];

// Filtro: nombre
$nombre = trim($_GET['nombre'] ?? '');
if ($nombre !== '') {
    $condiciones[]    = 'c.nombre LIKE :nombre';
    $params[':nombre'] = '%' . $nombre . '%';
}

// Filtro: tipo
$tipo = trim($_GET['tipo'] ?? '');
if ($tipo !== '') {
    $condiciones[] = 'EXISTS (
        SELECT 1
        FROM CARTA_TIPO ct
        JOIN TIPO t ON t.id = ct.tipo_id
        WHERE ct.carta_id = c.id AND t.nombre = :tipo
    )';
    $params[':tipo'] = $tipo;
}
// Filtros: subtipo y supertipo (misma estructura que el tipo)
$caracteristicas = [
    'subtipo'   => ['CARTA_SUBTIPO',   'SUBTIPO',   'subtipo_id'],
    'supertipo' => ['CARTA_SUPERTIPO', 'SUPERTIPO', 'supertipo_id'],
];

foreach ($caracteristicas as $parametro => [$puente, $catalogo, $columnaId]) {
    $valor = trim($_GET[$parametro] ?? '');
    if ($valor !== '') {
        $condiciones[] = "EXISTS (
            SELECT 1
            FROM $puente p
            JOIN $catalogo x ON x.id = p.$columnaId
            WHERE p.carta_id = c.id AND x.nombre = :$parametro
        )";
        $params[":$parametro"] = $valor;
    }
}
// Filtros: colores e identidad de color (modo "contiene" o "exacto")
$coloresValidos = ['Blanco', 'Azul', 'Negro', 'Rojo', 'Verde'];

$filtrosColor = [
    'colores'   => ['CARTA_COLOR',          'modo_color'],
    'identidad' => ['CARTA_COLOR_IDENTITY', 'modo_identidad'],
];

foreach ($filtrosColor as $parametro => [$tabla, $parametroModo]) {
    $pedidos = array_filter(array_map('trim', explode(',', $_GET[$parametro] ?? '')));
    $colores = array_values(array_intersect($coloresValidos, $pedidos));

    if (!$colores) {
        continue;
    }

    $modo = ($_GET[$parametroModo] ?? 'contiene') === 'exacto' ? 'exacto' : 'contiene';

    $marcadores = [];
    foreach ($colores as $i => $color) {
        $marcadores[]                = ":{$parametro}_$i";
        $params[":{$parametro}_$i"] = $color;
    }
    $lista = implode(', ', $marcadores);
    $n     = count($colores);
    $extra = $modo === 'exacto' ? "AND COUNT(*) = $n" : '';

    $condiciones[] = "c.id IN (
        SELECT cc.carta_id
        FROM $tabla cc
        JOIN COLOR col ON col.id = cc.color_id
        GROUP BY cc.carta_id
        HAVING SUM(col.nombre IN ($lista)) = $n $extra
    )";
}
// Filtro: habilidades (la carta debe tener todas las indicadas)
$habilidades = array_values(array_unique(
    array_filter(array_map('trim', explode(',', $_GET['habilidades'] ?? '')))
));

if ($habilidades) {
    $marcadores = [];
    foreach ($habilidades as $i => $habilidad) {
        $marcadores[]        = ":hab$i";
        $params[":hab$i"]    = $habilidad;
    }
    $lista = implode(', ', $marcadores);
    $n     = count($habilidades);

    $condiciones[] = "c.id IN (
        SELECT ch.carta_id
        FROM CARTA_HABILIDAD ch
        JOIN HABILIDAD h ON h.id = ch.habilidad_id
        WHERE h.nombre IN ($lista)
        GROUP BY ch.carta_id
        HAVING COUNT(DISTINCT h.id) = $n
    )";
}
// Filtro: valor de maná mínimo y máximo
$mvMin = $_GET['mv_min'] ?? '';
if ($mvMin !== '' && is_numeric($mvMin)) {
    $condiciones[]      = 'c.mana_value >= :mv_min';
    $params[':mv_min']  = $mvMin;
}

$mvMax = $_GET['mv_max'] ?? '';
if ($mvMax !== '' && is_numeric($mvMax)) {
    $condiciones[]      = 'c.mana_value <= :mv_max';
    $params[':mv_max']  = $mvMax;
}
// Filtros: fuerza y resistencia (solo se comparan los valores numéricos)
$estadisticas = ['fuerza' => 'power', 'resistencia' => 'toughness'];

foreach ($estadisticas as $parametro => $columna) {
    foreach (['min' => '>=', 'max' => '<='] as $limite => $operador) {
        $clave = "{$parametro}_{$limite}";
        $valor = $_GET[$clave] ?? '';

        if ($valor !== '' && is_numeric($valor)) {
            $condiciones[] = "(c.$columna REGEXP '^-?[0-9]+$'
                              AND CAST(c.$columna AS SIGNED) $operador :$clave)";
            $params[":$clave"] = (int)$valor;
        }
    }
}
// Filtros del coste de maná: sin coste, con X y mínimo de símbolos de color
if (($_GET['sin_coste'] ?? '') === '1') {
    $condiciones[] = 'NOT EXISTS (
        SELECT 1 FROM COSTE_MANA cm WHERE cm.carta_id = c.id
    )';
}

if (($_GET['coste_x'] ?? '') === '1') {
    $condiciones[] = "EXISTS (
        SELECT 1
        FROM COSTE_MANA cm
        JOIN COMPONENTE_COSTE cc ON cc.coste_mana_id = cm.id
        WHERE cm.carta_id = c.id AND cc.tipo = 'VARIABLE' AND cc.simbolo = 'X'
    )";
}

foreach (['W', 'U', 'B', 'R', 'G'] as $simbolo) {
    $minimo = $_GET["coste_$simbolo"] ?? '';

    if (ctype_digit($minimo) && (int)$minimo > 0) {
        $condiciones[] = "(SELECT COUNT(*)
            FROM COSTE_MANA cm
            JOIN COMPONENTE_COSTE cc ON cc.coste_mana_id = cm.id
            WHERE cm.carta_id = c.id
              AND cc.tipo = 'COLOR' AND cc.simbolo = :cs_$simbolo
        ) >= :cm_$simbolo";
        $params[":cs_$simbolo"] = $simbolo;
        $params[":cm_$simbolo"] = (int)$minimo;
    }
}
$where = $condiciones ? 'WHERE ' . implode(' AND ', $condiciones) : '';
// Ordenación: solo criterios de una lista fija
$ordenes = [
    'nombre'     => 'c.nombre',
    'valor_mana' => 'c.mana_value',
];
$orden     = $ordenes[$_GET['orden'] ?? 'nombre'] ?? $ordenes['nombre'];
$direccion = strtolower($_GET['direccion'] ?? 'asc') === 'desc' ? 'DESC' : 'ASC';
try {
    $pdo = obtenerConexion();

    // Total de cartas que cumplen los filtros (para paginar)
    $stmt = $pdo->prepare("SELECT COUNT(*) FROM CARTA c $where");
    foreach ($params as $clave => $valor) {
        $stmt->bindValue($clave, $valor);
    }
    $stmt->execute();
    $total = (int)$stmt->fetchColumn();

    // Una página de resultados
    $stmt = $pdo->prepare(
        "SELECT c.id, c.nombre, c.mana_cost, c.mana_value, c.power, c.toughness
         FROM CARTA c
         $where
         ORDER BY c.nombre
         LIMIT :limite OFFSET :offset"
    );
    foreach ($params as $clave => $valor) {
        $stmt->bindValue($clave, $valor);
    }
    $stmt->bindValue(':limite', $porPagina, PDO::PARAM_INT);
    $stmt->bindValue(':offset', $offset, PDO::PARAM_INT);
    $stmt->execute();

    echo json_encode([
        'pagina'     => $pagina,
        'por_pagina' => $porPagina,
        'total'      => $total,
        'resultados' => $stmt->fetchAll(),
    ], JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['error' => 'Error al consultar la base de datos']);
}