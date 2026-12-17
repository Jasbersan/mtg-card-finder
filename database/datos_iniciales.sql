-- ============================================================
-- MTG Card Finder - Datos iniciales
-- Ejecutar después de schema.sql y antes del importador.
-- Los cinco colores de Magic. El incoloro no es un color:
-- es la ausencia de colores, así que no tiene fila propia.
-- ============================================================

USE mtg_card_finder;

INSERT INTO COLOR (nombre) VALUES
    ('Blanco'),
    ('Azul'),
    ('Negro'),
    ('Rojo'),
    ('Verde');