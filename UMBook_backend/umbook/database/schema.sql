-- ============================================================
-- UMBook – Base de datos
-- Generada a partir del Diagrama de Clases de Análisis
-- Entidades: Usuario, SolicitudAmistad, Amistad, Notificacion,
--             Foto, Album, Comentario, Grupo
-- ============================================================

CREATE TABLE IF NOT EXISTS usuario (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT    NOT NULL,
    apellido        TEXT    NOT NULL,
    email           TEXT    NOT NULL UNIQUE,
    contrasena      TEXT    NOT NULL,          -- almacenada con hash bcrypt
    nombre_usuario  TEXT    NOT NULL UNIQUE,
    fecha_nac       TEXT,                      -- formato YYYY-MM-DD
    dias_cumple_config INTEGER DEFAULT 7,      -- CU02: n días configurados
    estado          TEXT    DEFAULT 'activo'   -- activo / restringido / deshabilitado
);

-- Foto de perfil / muro se puede extender, por ahora simplificado
CREATE TABLE IF NOT EXISTS solicitud_amistad (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    remitente_id    INTEGER NOT NULL REFERENCES usuario(id),
    destinatario_id INTEGER NOT NULL REFERENCES usuario(id),
    fecha_creacion  TEXT    DEFAULT (datetime('now')),
    estado          TEXT    DEFAULT 'pendiente'  -- pendiente / aceptada / rechazada
);

CREATE TABLE IF NOT EXISTS amistad (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario1_id     INTEGER NOT NULL REFERENCES usuario(id),
    usuario2_id     INTEGER NOT NULL REFERENCES usuario(id),
    fecha_creacion  TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS notificacion (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    destinatario_id INTEGER NOT NULL REFERENCES usuario(id),
    contenido       TEXT    NOT NULL,
    leida           INTEGER DEFAULT 0,          -- 0 = no leída, 1 = leída
    tipo            TEXT    DEFAULT 'general',  -- amistad / cumpleanos / comentario
    fecha_creacion  TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS album (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT    NOT NULL,
    creador_id      INTEGER NOT NULL REFERENCES usuario(id),
    fecha_creacion  TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS foto (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    url             TEXT    NOT NULL,
    creador_id      INTEGER NOT NULL REFERENCES usuario(id),
    album_id        INTEGER NOT NULL REFERENCES album(id),
    fecha_subida    TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS comentario (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    texto           TEXT    NOT NULL,
    autor_id        INTEGER NOT NULL REFERENCES usuario(id),
    foto_id         INTEGER NOT NULL REFERENCES foto(id),
    fecha_creacion  TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS grupo (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT    NOT NULL,
    propietario_id  INTEGER NOT NULL REFERENCES usuario(id)
);

CREATE TABLE IF NOT EXISTS grupo_miembros (
    grupo_id        INTEGER NOT NULL REFERENCES grupo(id),
    usuario_id      INTEGER NOT NULL REFERENCES usuario(id),
    PRIMARY KEY (grupo_id, usuario_id)
);
