-- Esquema inicial de StudyLock UNJBG para MySQL
-- Cada modulo es dueno de sus tablas; las referencias entre modulos son
-- identificadores logicos (id_estudiante, id_curso), no FOREIGN KEY cruzadas.

CREATE DATABASE IF NOT EXISTS studylock_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE studylock_db;

-- Modulo Academico ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS estudiante (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    codigo_unjbg VARCHAR(40) NOT NULL UNIQUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS curso (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL,
    nombre VARCHAR(160) NOT NULL,
    ciclo VARCHAR(20) NULL,
    turno VARCHAR(20) NULL,
    docente VARCHAR(120) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_curso_estudiante (id_estudiante),
    FOREIGN KEY (id_estudiante) REFERENCES estudiante(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS material_academico (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_curso INT NOT NULL,
    tipo VARCHAR(40) NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    url_archivo VARCHAR(500) NULL,
    texto_extraido TEXT NULL,
    fecha_subida DATETIME NULL,
    INDEX idx_material_curso (id_curso),
    FOREIGN KEY (id_curso) REFERENCES curso(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Modulo Microestudio ------------------------------------------------------

CREATE TABLE IF NOT EXISTS reto_microaprendizaje (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL,
    id_curso INT NULL,
    id_material INT NULL,
    tipo VARCHAR(20) NOT NULL DEFAULT 'quiz',
    enunciado TEXT NOT NULL,
    opciones TEXT NOT NULL,
    explicacion TEXT NULL,
    proximo_repaso DATE NULL,
    intervalo_dias INT NOT NULL DEFAULT 1,
    veces_vista INT NOT NULL DEFAULT 0,
    veces_acertada INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_reto_estudiante (id_estudiante),
    INDEX idx_reto_curso (id_curso)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS app_restringida (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL,
    package_name VARCHAR(150) NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    categoria VARCHAR(60) NULL,
    estado_bloqueo TINYINT(1) NOT NULL DEFAULT 1,
    INDEX idx_app_estudiante (id_estudiante)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS respuesta (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL,
    id_reto INT NOT NULL,
    respuesta_elegida INT NOT NULL,
    correcta TINYINT(1) NOT NULL,
    fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_respuesta_estudiante (id_estudiante),
    INDEX idx_respuesta_reto (id_reto),
    FOREIGN KEY (id_reto) REFERENCES reto_microaprendizaje(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Modulo Gamificacion ------------------------------------------------------

CREATE TABLE IF NOT EXISTS estadistica_progreso (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL UNIQUE,
    racha_dias INT NOT NULL DEFAULT 0,
    ultimo_dia_activo DATE NULL,
    total_respuestas INT NOT NULL DEFAULT 0,
    total_aciertos INT NOT NULL DEFAULT 0,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS estadistica_curso (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL,
    id_curso INT NOT NULL,
    total_respuestas INT NOT NULL DEFAULT 0,
    total_aciertos INT NOT NULL DEFAULT 0,
    INDEX idx_estadistica_curso (id_estudiante, id_curso)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS sesion_estudio (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL,
    id_curso INT NULL,
    iniciada_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finalizada_en DATETIME NULL,
    total_preguntas INT NOT NULL DEFAULT 0,
    aciertos INT NOT NULL DEFAULT 0,
    INDEX idx_sesion_estudiante (id_estudiante)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS recordatorio (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_estudiante INT NOT NULL,
    mensaje VARCHAR(255) NOT NULL,
    programado_para DATETIME NOT NULL,
    enviado TINYINT(1) NOT NULL DEFAULT 0,
    INDEX idx_recordatorio_estudiante (id_estudiante)
) ENGINE=InnoDB;
