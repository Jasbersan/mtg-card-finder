<?php

require __DIR__ . '/conexion.php';

$pdo = obtenerConexion();
$total = $pdo->query('SELECT COUNT(*) FROM CARTA')->fetchColumn();

echo "Conexión correcta. Cartas en la base de datos: $total\n";