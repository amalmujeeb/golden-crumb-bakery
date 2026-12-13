CREATE DATABASE IF NOT EXISTS golden_crumb_bakery CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE golden_crumb_bakery;

CREATE TABLE users (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 name VARCHAR(120) NOT NULL,
 email VARCHAR(190) NOT NULL UNIQUE,
 phone VARCHAR(30) NULL,
 password_hash VARCHAR(255) NOT NULL,
 role ENUM('customer','admin') NOT NULL DEFAULT 'customer',
 is_active TINYINT(1) NOT NULL DEFAULT 1,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE categories (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 name VARCHAR(80) NOT NULL UNIQUE,
 slug VARCHAR(100) NOT NULL UNIQUE,
 is_active TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB;

CREATE TABLE products (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 category_id BIGINT UNSIGNED NOT NULL,
 name VARCHAR(160) NOT NULL,
 slug VARCHAR(180) NOT NULL UNIQUE,
 description TEXT NULL,
 price DECIMAL(10,2) NOT NULL,
 stock INT UNSIGNED NOT NULL DEFAULT 0,
 image_url VARCHAR(500) NULL,
 is_featured TINYINT(1) NOT NULL DEFAULT 0,
 is_active TINYINT(1) NOT NULL DEFAULT 1,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 CONSTRAINT fk_products_category FOREIGN KEY(category_id) REFERENCES categories(id),
 INDEX idx_products_category_active(category_id,is_active)
) ENGINE=InnoDB;

CREATE TABLE cart_items (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 user_id BIGINT UNSIGNED NOT NULL,
 product_id BIGINT UNSIGNED NOT NULL,
 quantity INT UNSIGNED NOT NULL,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 UNIQUE KEY uq_cart_user_product(user_id,product_id),
 FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
 FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE orders (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 user_id BIGINT UNSIGNED NOT NULL,
 status ENUM('pending','confirmed','preparing','ready','out_for_delivery','delivered','cancelled') NOT NULL DEFAULT 'pending',
 subtotal DECIMAL(10,2) NOT NULL,
 discount DECIMAL(10,2) NOT NULL DEFAULT 0,
 delivery_fee DECIMAL(10,2) NOT NULL DEFAULT 0,
 total DECIMAL(10,2) NOT NULL,
 delivery_address TEXT NOT NULL,
 contact_phone VARCHAR(30) NOT NULL,
 notes TEXT NULL,
 idempotency_key VARCHAR(100) NULL UNIQUE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
 FOREIGN KEY(user_id) REFERENCES users(id),
 INDEX idx_orders_status_created(status,created_at)
) ENGINE=InnoDB;

CREATE TABLE order_items (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 order_id BIGINT UNSIGNED NOT NULL,
 product_id BIGINT UNSIGNED NULL,
 product_name VARCHAR(160) NOT NULL,
 quantity INT UNSIGNED NOT NULL,
 unit_price DECIMAL(10,2) NOT NULL,
 line_total DECIMAL(10,2) NOT NULL,
 FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE,
 FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE payments (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 order_id BIGINT UNSIGNED NOT NULL UNIQUE,
 method ENUM('cash_on_delivery') NOT NULL DEFAULT 'cash_on_delivery',
 status ENUM('pending','paid','refunded') NOT NULL DEFAULT 'pending',
 amount DECIMAL(10,2) NOT NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE invoices (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 order_id BIGINT UNSIGNED NOT NULL UNIQUE,
 invoice_number VARCHAR(32) NOT NULL UNIQUE,
 issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(order_id) REFERENCES orders(id)
) ENGINE=InnoDB;

CREATE TABLE notifications (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 user_id BIGINT UNSIGNED NULL,
 order_id BIGINT UNSIGNED NULL,
 channel ENUM('email','system') NOT NULL,
 subject VARCHAR(190) NOT NULL,
 status ENUM('queued','sent','failed') NOT NULL DEFAULT 'queued',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL,
 FOREIGN KEY(order_id) REFERENCES orders(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE password_resets (
 id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
 user_id BIGINT UNSIGNED NOT NULL,
 token_hash CHAR(64) NOT NULL UNIQUE,
 expires_at DATETIME NOT NULL,
 used_at DATETIME NULL,
 FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

INSERT INTO categories(name,slug) VALUES
('Cakes','cakes'),('Cupcakes','cupcakes'),('Bread','bread'),('Pastries','pastries'),('Cookies','cookies'),('Desserts','desserts');
INSERT INTO products(category_id,name,slug,description,price,stock,image_url,is_featured) VALUES
(1,'Vanilla Celebration Cake','vanilla-celebration-cake','Soft vanilla sponge with silky buttercream, made fresh to order.',2850.00,12,'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=85',1),
(2,'Chocolate Cupcake Box','chocolate-cupcake-box','Six rich cocoa cupcakes finished with chocolate frosting.',1650.00,24,'https://images.unsplash.com/photo-1486427944299-d1955d23e34d?auto=format&fit=crop&w=900&q=85',1),
(3,'Country Sourdough Loaf','country-sourdough-loaf','Slow-fermented crusty loaf with a tender, open crumb.',950.00,18,'https://images.unsplash.com/photo-1585478259715-876acc5be8eb?auto=format&fit=crop&w=900&q=85',1),
(4,'Butter Croissants','butter-croissants','Flaky, all-butter croissants baked golden each morning.',780.00,20,'https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=900&q=85',1),
(5,'Brown Butter Cookies','brown-butter-cookies','Chewy cookies with browned butter and dark chocolate.',600.00,30,'https://images.unsplash.com/photo-1499636136210-6f4ee915583e?auto=format&fit=crop&w=900&q=85',0),
(6,'Seasonal Berry Tart','seasonal-berry-tart','Vanilla custard tart topped with seasonal berries.',1950.00,8,'https://images.unsplash.com/photo-1464349095431-e9a21285b5f3?auto=format&fit=crop&w=900&q=85',0),
(1,'Pistachio Rose Layer Cake','pistachio-rose-layer-cake','Pistachio sponge, rose cream and a delicate roasted nut finish. Serves 8–10.',4200.00,7,'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=85',1),
(1,'Carrot Walnut Tea Cake','carrot-walnut-tea-cake','Moist spiced carrot cake with toasted walnuts and cream cheese frosting.',2400.00,9,'https://images.unsplash.com/photo-1621303837174-89787a7d4729?auto=format&fit=crop&w=900&q=85',0),
(2,'Lemon Meringue Cupcakes','lemon-meringue-cupcakes','Bright lemon curd centre, soft vanilla crumb and toasted meringue.',1850.00,16,'https://images.unsplash.com/photo-1486427944299-d1955d23e34d?auto=format&fit=crop&w=900&q=85',1),
(2,'Red Velvet Cupcake Box','red-velvet-cupcake-box','Six cocoa-red cupcakes with smooth cream cheese frosting.',1750.00,14,'https://images.unsplash.com/photo-1519869325930-281384150729?auto=format&fit=crop&w=900&q=85',0),
(3,'Multigrain Seed Loaf','multigrain-seed-loaf','Hearty wholegrain loaf with sunflower, pumpkin and sesame seeds.',1100.00,15,'https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=900&q=85',0),
(4,'Almond Custard Danish','almond-custard-danish','Laminated pastry filled with vanilla custard and toasted almonds.',920.00,11,'https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=900&q=85',0),
(4,'Cinnamon Morning Rolls','cinnamon-morning-rolls','Soft spiral rolls with cinnamon sugar and a light vanilla glaze.',850.00,13,'https://images.unsplash.com/photo-1509365465985-25d11c17e812?auto=format&fit=crop&w=900&q=85',1),
(5,'Sea Salt Chocolate Cookies','sea-salt-chocolate-cookies','Dark chocolate chunk cookies finished with flaky sea salt.',680.00,25,'https://images.unsplash.com/photo-1499636136210-6f4ee915583e?auto=format&fit=crop&w=900&q=85',1),
(5,'Oat & Raisin Cookies','oat-raisin-cookies','Chewy rolled-oat cookies with plump raisins and warm spice.',540.00,22,'https://images.unsplash.com/photo-1499636136210-6f4ee915583e?auto=format&fit=crop&w=900&q=85',0),
(6,'Chocolate Fudge Brownies','chocolate-fudge-brownies','Deep cocoa brownies with a soft centre and crisp top.',1250.00,18,'https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=900&q=85',1),
(6,'Strawberry Cheesecake Cups','strawberry-cheesecake-cups','Creamy baked cheesecake layered with strawberry compote.',1450.00,10,'https://images.unsplash.com/photo-1567171466295-4afa63d45416?auto=format&fit=crop&w=900&q=85',0);

-- Demo-only customer logins use the reserved example.test domain and shared password DemoCustomer2026!.
INSERT INTO users(name,email,phone,password_hash,role) VALUES
('Ayesha Nizam','ayesha.nizam@example.test','+94 77 204 8193','$2y$12$s7MKaLzDAjdA7MZeTl6lZux9.Pj6wH.bTEugxRy6k69lTjEc5.vRq','customer'),
('Kasun Silva','kasun.silva@example.test','+94 71 582 4601','$2y$12$s7MKaLzDAjdA7MZeTl6lZux9.Pj6wH.bTEugxRy6k69lTjEc5.vRq','customer'),
('Nadeesha Perera','nadeesha.perera@example.test','+94 76 390 1274','$2y$12$s7MKaLzDAjdA7MZeTl6lZux9.Pj6wH.bTEugxRy6k69lTjEc5.vRq','customer'),
('Maya Fernando','maya.fernando@example.test','+94 75 441 8062','$2y$12$s7MKaLzDAjdA7MZeTl6lZux9.Pj6wH.bTEugxRy6k69lTjEc5.vRq','customer'),
('Rifka Majeed','rifka.majeed@example.test','+94 72 618 9350','$2y$12$s7MKaLzDAjdA7MZeTl6lZux9.Pj6wH.bTEugxRy6k69lTjEc5.vRq','customer');
