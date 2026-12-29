-- Run from the project root:  mysql -u root -p < sql/wildlife.sql
DROP DATABASE IF EXISTS wildlife;
CREATE DATABASE wildlife;
USE wildlife;
CREATE TABLE species (
  id INT PRIMARY KEY, country VARCHAR(60) NOT NULL, common_name VARCHAR(80) NOT NULL,
  scientific_name VARCHAR(100) NOT NULL, designation VARCHAR(80),
  iucn_code ENUM('LC','NT','VU','EN','CR','EW','EX') NOT NULL,
  iucn_year INT, trend VARCHAR(20), trend_basis VARCHAR(100));
CREATE TABLE population (
  species_id INT, year INT, estimate INT NOT NULL, scope VARCHAR(100),
  source VARCHAR(100) NOT NULL, url VARCHAR(300) NOT NULL,
  PRIMARY KEY (species_id, year, scope), FOREIGN KEY (species_id) REFERENCES species(id));
SOURCE sql/data.sql;

-- 1. Threatened species
SELECT country, common_name, iucn_code FROM species WHERE iucn_code IN ('VU','EN','CR');
-- 2. Latest estimate per species
SELECT s.country, s.common_name, p.estimate, p.year, p.scope, p.source
FROM species s JOIN population p ON p.species_id = s.id
WHERE p.year = (SELECT MAX(year) FROM population WHERE species_id = s.id);
-- 3. Change between estimates (MySQL 8+)
SELECT species_id, year, estimate,
  ROUND(100 * (estimate / LAG(estimate) OVER (PARTITION BY species_id ORDER BY year) - 1), 1) AS pct_change
FROM population;
