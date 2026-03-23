-- Création de la base
CREATE DATABASE IF NOT EXISTS woodytoys;
USE woodytoys;

-- Table produits
CREATE TABLE IF NOT EXISTS products (
    id mediumint(8) unsigned NOT NULL auto_increment,
    product_name varchar(255) default NULL,
    product_price varchar(255) default NULL,
    PRIMARY KEY (id)
) AUTO_INCREMENT=1;

-- Insertion des données
INSERT INTO products (product_name, product_price) VALUES
    ('Set de 100 cubes multicolores', '50'),
    ('Yoyo', '10'),
    ('Circuit de billes', '75'),
    ('Arc à flèches', '20'),
    ('Maison de poupées', '150');

-- Création de l'utilisateur non privilégié
CREATE USER IF NOT EXISTS 'wt-user'@'php' IDENTIFIED BY 'wt-pwd-2024';
GRANT SELECT ON woodytoys.* TO 'wt-user'@'php';
FLUSH PRIVILEGES;
