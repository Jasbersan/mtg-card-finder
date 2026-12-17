-- ============================================================
-- MTG Card Finder - Esquema de la base de datos (MySQL)
-- Estado final del modelo: 16 tablas.
-- Uso: ejecutar este script en un servidor MySQL vacío.
-- ============================================================

CREATE DATABASE IF NOT EXISTS mtg_card_finder
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE mtg_card_finder;

-- ------------------------------------------------------------
-- Entidades principales
-- ------------------------------------------------------------

-- Carta lógica: se identifica por el Oracle ID de origen.
CREATE TABLE CARTA (
    id               INT UNSIGNED  AUTO_INCREMENT,
    oracle_id        CHAR(36)      NOT NULL,
    nombre           VARCHAR(255)  NOT NULL,
    mana_cost        VARCHAR(255),
    mana_value       DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    texto            TEXT          NULL,
    power            VARCHAR(20)   NULL,
    toughness        VARCHAR(20)   NULL,
    es_transformable BOOLEAN       NOT NULL DEFAULT FALSE,
    es_dividida      BOOLEAN       NOT NULL DEFAULT FALSE,

    PRIMARY KEY (id),
    UNIQUE KEY uq_carta_oracle_id (oracle_id),
    INDEX idx_carta_nombre (nombre),
    INDEX idx_carta_mana_value (mana_value)
);

-- Edición de la que procede una impresión.
CREATE TABLE `SET` (
    id     INT UNSIGNED AUTO_INCREMENT,
    codigo VARCHAR(20)  NOT NULL,
    nombre VARCHAR(255) NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_set_codigo (codigo)
);

-- Impresión concreta de una carta en una edición.
CREATE TABLE IMPRESION (
    id               INT UNSIGNED AUTO_INCREMENT,
    carta_id         INT UNSIGNED NOT NULL,
    set_id           INT UNSIGNED NOT NULL,
    collector_number VARCHAR(50)  NOT NULL,
    mtgjson_uuid     CHAR(36)     NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_impresion_uuid (mtgjson_uuid),
    INDEX idx_impresion_carta (carta_id),
    INDEX idx_impresion_set (set_id),
    CONSTRAINT fk_impresion_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_impresion_set
        FOREIGN KEY (set_id) REFERENCES `SET`(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

-- ------------------------------------------------------------
-- Colores e identidad de color
-- ------------------------------------------------------------

CREATE TABLE COLOR (
    id     INT UNSIGNED AUTO_INCREMENT,
    nombre VARCHAR(20)  NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_color_nombre (nombre)
);

CREATE TABLE CARTA_COLOR (
    carta_id INT UNSIGNED NOT NULL,
    color_id INT UNSIGNED NOT NULL,

    PRIMARY KEY (carta_id, color_id),
    INDEX idx_carta_color_color (color_id),
    CONSTRAINT fk_carta_color_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_carta_color_color
        FOREIGN KEY (color_id) REFERENCES COLOR(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE CARTA_COLOR_IDENTITY (
    carta_id INT UNSIGNED NOT NULL,
    color_id INT UNSIGNED NOT NULL,

    PRIMARY KEY (carta_id, color_id),
    INDEX idx_color_identity_color (color_id),
    CONSTRAINT fk_color_identity_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_color_identity_color
        FOREIGN KEY (color_id) REFERENCES COLOR(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

-- ------------------------------------------------------------
-- Tipos, subtipos y supertipos
-- ------------------------------------------------------------

CREATE TABLE TIPO (
    id     INT UNSIGNED AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_tipo_nombre (nombre)
);

CREATE TABLE CARTA_TIPO (
    carta_id INT UNSIGNED NOT NULL,
    tipo_id  INT UNSIGNED NOT NULL,

    PRIMARY KEY (carta_id, tipo_id),
    INDEX idx_carta_tipo_tipo (tipo_id),
    CONSTRAINT fk_carta_tipo_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_carta_tipo_tipo
        FOREIGN KEY (tipo_id) REFERENCES TIPO(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE SUBTIPO (
    id     INT UNSIGNED AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_subtipo_nombre (nombre)
);

CREATE TABLE CARTA_SUBTIPO (
    carta_id   INT UNSIGNED NOT NULL,
    subtipo_id INT UNSIGNED NOT NULL,

    PRIMARY KEY (carta_id, subtipo_id),
    INDEX idx_carta_subtipo_subtipo (subtipo_id),
    CONSTRAINT fk_carta_subtipo_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_carta_subtipo_subtipo
        FOREIGN KEY (subtipo_id) REFERENCES SUBTIPO(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE SUPERTIPO (
    id     INT UNSIGNED AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_supertipo_nombre (nombre)
);

CREATE TABLE CARTA_SUPERTIPO (
    carta_id     INT UNSIGNED NOT NULL,
    supertipo_id INT UNSIGNED NOT NULL,

    PRIMARY KEY (carta_id, supertipo_id),
    INDEX idx_carta_supertipo_supertipo (supertipo_id),
    CONSTRAINT fk_carta_supertipo_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_carta_supertipo_supertipo
        FOREIGN KEY (supertipo_id) REFERENCES SUPERTIPO(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

-- ------------------------------------------------------------
-- Habilidades (palabras clave estructuradas)
-- ------------------------------------------------------------

CREATE TABLE HABILIDAD (
    id     INT UNSIGNED AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_habilidad_nombre (nombre)
);

CREATE TABLE CARTA_HABILIDAD (
    carta_id     INT UNSIGNED NOT NULL,
    habilidad_id INT UNSIGNED NOT NULL,

    PRIMARY KEY (carta_id, habilidad_id),
    INDEX idx_carta_habilidad_habilidad (habilidad_id),
    CONSTRAINT fk_carta_habilidad_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_carta_habilidad_habilidad
        FOREIGN KEY (habilidad_id) REFERENCES HABILIDAD(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

-- ------------------------------------------------------------
-- Coste de maná
-- ------------------------------------------------------------

-- Una carta tiene como máximo un coste (relación 1:1).
CREATE TABLE COSTE_MANA (
    id       INT UNSIGNED AUTO_INCREMENT,
    carta_id INT UNSIGNED NOT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY uq_coste_mana_carta (carta_id),
    CONSTRAINT fk_coste_mana_carta
        FOREIGN KEY (carta_id) REFERENCES CARTA(id)
        ON UPDATE CASCADE ON DELETE CASCADE
);

-- Cada símbolo del coste es un componente (genérico, color, híbrido...).
CREATE TABLE COMPONENTE_COSTE (
    id            INT UNSIGNED AUTO_INCREMENT,
    coste_mana_id INT UNSIGNED NOT NULL,
    tipo          VARCHAR(30)  NOT NULL,
    simbolo       VARCHAR(30)  NOT NULL,
    cantidad      INT UNSIGNED NOT NULL DEFAULT 1,

    PRIMARY KEY (id),
    INDEX idx_componente_coste (coste_mana_id),
    CONSTRAINT fk_componente_coste_coste
        FOREIGN KEY (coste_mana_id) REFERENCES COSTE_MANA(id)
        ON UPDATE CASCADE ON DELETE CASCADE
);