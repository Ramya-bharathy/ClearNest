-- Run as the MySQL root user. CHANGE THE PASSWORD below before running.
CREATE DATABASE IF NOT EXISTS clearnest_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'clearnest_user'@'localhost' IDENTIFIED BY 'mysql123';
GRANT ALL PRIVILEGES ON clearnest_db.* TO 'clearnest_user'@'localhost';
FLUSH PRIVILEGES;
notepad docs\mysql_setup.sql
