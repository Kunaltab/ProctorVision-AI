-- Optional MySQL setup. Account data is created through the application.
CREATE DATABASE IF NOT EXISTS quizo
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE quizo;

CREATE TABLE IF NOT EXISTS sign_up (
    email VARCHAR(254) NOT NULL PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
