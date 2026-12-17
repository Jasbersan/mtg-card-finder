<?php

require __DIR__ . '/conexion.php';

header('Content-Type: application/json; charset=utf-8');

$id = filter_input(INPUT_GET, 'id', FILTER_VALIDATE_INT);

if (!$id || $id < 1) {
    http_response_code(400);
    echo json_encode(['error' => 'Identificador de carta no válido']);
    exit;
}

try {
    $pdo = obtenerConexion();

    // Datos propios de la carta
    $stmt = $pdo->prepare(
        'SELECT id, oracle_id, nombre, mana_cost, mana_value, texto,
                power, toughness, es_transformable, es_dividida
         FROM CARTA
         WHERE id = :id'
    );
    $stmt->bindValue(':id', $id, PDO::PARAM_INT);
    $stmt->execute();
    $carta = $stmt->fetch();

    if (!$carta) {
        http_response_code(404);
        echo json_encode(['error' => 'Carta no encontrada']);
        exit;
    }

    $carta['es_transformable'] = (bool)$carta['es_transformable'];
    $carta['es_dividida']      = (bool)$carta['es_dividida'];

    // Características: tabla puente, catálogo y columna de enlace
    $caracteristicas = [
        'colores'         => ['CARTA_COLOR',          'COLOR',     'color_id'],
        'identidad_color' => ['CARTA_COLOR_IDENTITY', 'COLOR',     'color_id'],
        'tipos'           => ['CARTA_TIPO',           'TIPO',      'tipo_id'],
        'subtipos'        => ['CARTA_SUBTIPO',        'SUBTIPO',   'subtipo_id'],
        'supertipos'      => ['CARTA_SUPERTIPO',      'SUPERTIPO', 'supertipo_id'],
        'habilidades'     => ['CARTA_HABILIDAD',      'HABILIDAD', 'habilidad_id'],
    ];

    foreach ($caracteristicas as $clave => [$puente, $catalogo, $columna]) {
        $stmt = $pdo->prepare(
            "SELECT x.nombre
             FROM $puente p
             JOIN $catalogo x ON x.id = p.$columna
             WHERE p.carta_id = :id
             ORDER BY x.nombre"
        );
        $stmt->bindValue(':id', $id, PDO::PARAM_INT);
        $stmt->execute();
        $carta[$clave] = $stmt->fetchAll(PDO::FETCH_COLUMN);
    }

    // Impresiones de la carta
    $stmt = $pdo->prepare(
        'SELECT s.codigo AS set_codigo, s.nombre AS edicion, i.collector_number
         FROM IMPRESION i
         JOIN `SET` s ON s.id = i.set_id
         WHERE i.carta_id = :id
         ORDER BY s.nombre, i.collector_number'
    );
    $stmt->bindValue(':id', $id, PDO::PARAM_INT);
    $stmt->execute();
    $carta['impresiones'] = $stmt->fetchAll();

    echo json_encode($carta, JSON_UNESCAPED_UNICODE);

} catch (PDOException $e) {
    http_response_code(500);
    echo json_encode(['error' => 'Error al consultar la base de datos']);
}